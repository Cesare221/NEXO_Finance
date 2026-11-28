import isolated_checks
from datetime import datetime, timedelta, timezone, date
from decimal import Decimal
import json
from pathlib import Path
from tests.conftest import Base, engine_test, TestingSessionLocal
from app.models.user import User
from app.models.account_action_token import AccountActionToken
from app.maintenance import purge_expired_security_records
from app.services import financial_service as fs
from app.core.observability import scrub_sentry_event

Base.metadata.create_all(engine_test)
with TestingSessionLocal() as db:
    user=User(name='Synthetic',email='cutoff@example.test',password_hash='not-a-real-hash')
    db.add(user); db.commit()
    for days in (1,29,31):
        db.add(AccountActionToken(user_id=user.id,purpose='verify_email',token_hash='synthetic-'+str(days),expires_at=datetime.now(timezone.utc)-timedelta(days=days)))
    db.commit()
    a=fs.create_account(db,user.id,'Test','checking','0',None,None)
    fs.create_transaction(db,user.id,'income',a.id,None,Decimal('100'),'Before period',date(2026,9,1),'manual')
    fs.create_transaction(db,user.id,'income',a.id,None,Decimal('50'),'Within period',date(2026,10,1),'manual')
    d=fs.get_dashboard(db,user.id,date(2026,9,27),date(2026,10,26),2)
    before=db.query(AccountActionToken).count()
    purged=purge_expired_security_records(TestingSessionLocal)
    db.expire_all()
    after=db.query(AccountActionToken).count()
    scrubbed=scrub_sentry_event({'request':{'url':'https://audit.invalid/?token=SYNTHETIC','query_string':'token=SYNTHETIC'},'exception':{'values':[{'value':'synthetic@example.test'}]}},None)
    evidence={'retention':{'expired_ages_days':[1,29,31],'before':before,'after':after,'deleted':purged['account_action_tokens_deleted']},'dashboard_period':{'period_income':str(d['period_income']),'chart_income':str(sum(x['income'] for x in d['cash_flow']))},'python_scrub':{'url_query_retained':'SYNTHETIC' in str(scrubbed.get('request')),'exception_text_retained':'synthetic@example.test' in str(scrubbed.get('exception'))}}
Path(__file__).with_name('additional-probes.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
print(json.dumps(evidence,indent=2))
