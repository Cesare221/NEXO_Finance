"""Non-destructive reproductions on an ephemeral SQLite database only."""
import isolated_checks
import json
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
import pyotp
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from sqlalchemy import event
from tests.conftest import Base, engine_test, TestingSessionLocal
from app.main import app
from app.core.config import settings
from app.core.rate_limit import auth_rate_limiter
from app.models.transaction import Transaction
from app.models.billing_statement import BillingStatement
from app.models.action_execution import ActionExecution
from app.models.action_proposal import ActionProposal
from app.services import auth_service as auth, financial_service as fs, mfa_service as mfa, assistant_service as ai

settings.mfa_encryption_keys = "v1:" + Fernet.generate_key().decode()
settings.mfa_active_key_version = "v1"
Base.metadata.create_all(engine_test)
db = TestingSessionLocal()
client = TestClient(app)
password = "SyntheticAudit!2026"
user = auth.register_user(db, "Pessoa Sintetica", "audit@example.test", password, True)
user.email_verified_at = datetime.now(timezone.utc)
db.commit()
login = auth.login_user(db, user.email, password)
headers = {"Authorization": "Bearer " + login.access_token}
results = {}

auth.logout_user(db, user.id, login.refresh_token)
results["revoked_session"] = {
    "access_after_logout_http": client.get("/auth/me", headers=headers).status_code,
    "refresh_after_logout_http": client.post("/auth/refresh", json={"refresh_token":login.refresh_token}).status_code,
}
auth_rate_limiter.clear()
secret, _ = mfa.start_totp_enrollment(db, user, password)
mfa.confirm_totp_enrollment(db, user, pyotp.TOTP(secret).now())
before = mfa.get_mfa_status(db,user.id)[0]
response = client.post("/auth/mfa/enroll", headers=headers, json={"password":password})
db.expire_all()
results["mfa_reenrollment"] = {"enabled_before":before,"reenroll_http":response.status_code,"enabled_after":mfa.get_mfa_status(db,user.id)[0],"next_login_status":auth.login_user(db,user.email,password).status}

a = fs.create_account(db,user.id,"Origem","checking","100.00",None,None)
b = fs.create_account(db,user.id,"Destino","checking","0.00",None,None)
transfer = fs.create_transfer(db,user.id,a.id,b.id,Decimal("25.00"),"Teste",date(2026,10,1))
before = str(fs.get_account_balance(db,user.id,a.id)+fs.get_account_balance(db,user.id,b.id))
response = client.delete(f"/financial/transactions/{transfer.out_transaction_id}",headers=headers)
db.expire_all()
results["transfer_leg_deletion"] = {"delete_http":response.status_code,"combined_before":before,"combined_after":str(fs.get_account_balance(db,user.id,a.id)+fs.get_account_balance(db,user.id,b.id))}

card=fs.create_credit_card(db,user.id,"Cartao teste",Decimal("1000"),10,20,a.id)
purchase=fs.create_card_purchase(db,user.id,card["id"],Decimal("100"),"Compra",None,date(2026,10,1))
statement_id=purchase.statement_id
response=client.delete(f"/financial/transactions/{purchase.id}",headers=headers)
db.expire_all()
statement=db.get(BillingStatement,statement_id)
results["purchase_deletion"]={"delete_http":response.status_code,"statement_total_after_delete":str(statement.total_amount),"active_purchases":db.query(Transaction).filter(Transaction.statement_id==statement_id,Transaction.type=="card_purchase",Transaction.is_deleted.is_(False)).count()}
fs.pay_statement(db,user.id,statement_id,date(2026,10,2))
fs.create_card_purchase(db,user.id,card["id"],Decimal("25"),"Compra tardia",None,date(2026,10,3))
db.expire_all()
statement=db.get(BillingStatement,statement_id)
results["purchase_after_paid"]={"status":statement.status,"total":str(statement.total_amount),"paid":str(statement.paid_amount),"dashboard_open_total":str(fs.get_dashboard(db,user.id)["open_statement_total"]),"used_limit":str(fs.list_credit_cards(db,user.id)[0]["used_limit"])}

plan=fs.create_installment_plan(db,user.id,"expense",a.id,None,Decimal("0.04"),6,"Centavos",date(2026,10,1))
results["installment_rounding"]={"total":"0.04","count":6,"amounts":[str(x.amount) for x in plan.installments]}

rule=fs.create_recurring_rule(db,user.id,"expense",a.id,None,Decimal("10"),"Recorrente","monthly",date(2026,10,1))
for _ in range(2): fs.confirm_recurring_rule(db,user.id,rule.id,None,date(2026,10,1))
results["recurring_retry"]={"same_date_transactions":db.query(Transaction).filter(Transaction.origin=="recurring",Transaction.occurred_on==date(2026,10,1)).count(),"next_occurrence":str(rule.next_occurrence_on)}

proposal=ai.create_proposal(db,user.id,None,"create_transaction",{"type":"expense","account_id":a.id,"amount":"7.00","description":"Atomic audit","occurred_on":"2026-10-01"},"Teste",{},None,"synthetic-audit-atomic")
proposal_id=proposal.id
def injected_failure(*args): raise RuntimeError("Synthetic failure before execution insert")
event.listen(ActionExecution,"before_insert",injected_failure)
try:
    ai.confirm_proposal(db,user.id,proposal_id)
except RuntimeError:
    db.rollback()
finally:
    event.remove(ActionExecution,"before_insert",injected_failure)
db.expire_all()
results["proposal_atomicity"]={"proposal_status":db.get(ActionProposal,proposal_id).status,"persisted_transactions":db.query(Transaction).filter(Transaction.description=="Atomic audit").count(),"execution_records":db.query(ActionExecution).filter(ActionExecution.proposal_id==proposal_id).count()}

other=auth.register_user(db,"Outra Pessoa","other@example.test",password,True)
other.email_verified_at=datetime.now(timezone.utc); db.commit()
other_login=auth.login_user(db,other.email,password)
other_headers={"Authorization":"Bearer "+other_login.access_token}
results["isolation_positive_control"]={"foreign_balance_http":client.get(f"/financial/accounts/{a.id}/balance",headers=other_headers).status_code,"foreign_delete_http":client.delete(f"/financial/transactions/{purchase.id}",headers=other_headers).status_code}
out=Path(__file__).with_name("reproductions.json")
out.write_text(json.dumps(results,indent=2),encoding="utf-8")
print(json.dumps(results,indent=2))
db.close()
