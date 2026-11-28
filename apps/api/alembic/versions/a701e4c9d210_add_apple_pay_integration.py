"""Add Apple Pay integration without changing existing financial records.

Revision ID: a701e4c9d210
Revises: e3b7a12c9d40
"""
from alembic import op
import sqlalchemy as sa

revision = 'a701e4c9d210'
down_revision = 'e3b7a12c9d40'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('apple_pay_integrations',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True),
        sa.Column('enabled', sa.Boolean(), nullable=False),
        sa.Column('token_hash', sa.String(64), unique=True),
        sa.Column('default_category_id', sa.Integer(), sa.ForeignKey('categories.id', ondelete='SET NULL')),
        sa.Column('default_reference', sa.String(80)),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        *[sa.Column(name, sa.DateTime(timezone=True)) for name in ('last_used_at', 'last_sync_at', 'revoked_at', 'expires_at')],
    )
    op.create_table('apple_pay_mappings',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('integration_id', sa.Integer(), sa.ForeignKey('apple_pay_integrations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('external_reference', sa.String(80), nullable=False),
        sa.Column('account_id', sa.Integer(), sa.ForeignKey('financial_accounts.id', ondelete='CASCADE')),
        sa.Column('card_id', sa.Integer(), sa.ForeignKey('credit_cards.id', ondelete='CASCADE')),
        sa.UniqueConstraint('integration_id', 'external_reference', name='uq_apple_pay_mapping'),
        sa.CheckConstraint('(account_id IS NULL) <> (card_id IS NULL)', name='ck_apple_pay_mapping_target'),
    )
    op.create_index('ix_apple_pay_mappings_integration_id', 'apple_pay_mappings', ['integration_id'])
    op.create_table('apple_pay_category_rules',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('integration_id', sa.Integer(), sa.ForeignKey('apple_pay_integrations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('merchant_key', sa.String(200), nullable=False),
        sa.Column('category_id', sa.Integer(), sa.ForeignKey('categories.id', ondelete='CASCADE'), nullable=False),
        sa.UniqueConstraint('integration_id', 'merchant_key', name='uq_apple_pay_category_rule'),
    )
    op.create_index('ix_apple_pay_category_rules_integration_id', 'apple_pay_category_rules', ['integration_id'])
    op.create_table('apple_pay_events',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('integration_id', sa.Integer(), sa.ForeignKey('apple_pay_integrations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('external_id', sa.String(36), nullable=False),
        sa.Column('payload_hash', sa.String(64), nullable=False),
        sa.Column('payload', sa.JSON(), nullable=False),
        sa.Column('occurred_on', sa.Date(), nullable=False),
        sa.Column('card_reference', sa.String(80)),
        sa.Column('status', sa.String(20), nullable=False),
        sa.Column('transaction_id', sa.Integer()),
        sa.Column('review_required', sa.Boolean(), nullable=False),
        sa.Column('error_code', sa.String(40)),
        sa.Column('received_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('processed_at', sa.DateTime(timezone=True)),
        sa.UniqueConstraint('integration_id', 'external_id', name='uq_apple_pay_event'),
    )
    op.create_index('ix_apple_pay_events_integration_id', 'apple_pay_events', ['integration_id'])
    op.create_index('ix_apple_pay_events_occurred_on', 'apple_pay_events', ['occurred_on'])
    with op.batch_alter_table('transactions') as batch:
        batch.add_column(sa.Column('integration_event_id', sa.Integer()))
        batch.add_column(sa.Column('merchant_original', sa.String(200)))
        batch.add_column(sa.Column('occurred_at', sa.DateTime(timezone=True)))
        batch.add_column(sa.Column('currency', sa.String(3)))
        batch.create_foreign_key('fk_transactions_apple_pay_event', 'apple_pay_events', ['integration_event_id'], ['id'], ondelete='SET NULL')
        batch.create_unique_constraint('uq_transactions_apple_pay_event', ['integration_event_id'])


def downgrade():
    with op.batch_alter_table('transactions') as batch:
        batch.drop_constraint('uq_transactions_apple_pay_event', type_='unique')
        batch.drop_constraint('fk_transactions_apple_pay_event', type_='foreignkey')
        for name in ('currency', 'occurred_at', 'merchant_original', 'integration_event_id'):
            batch.drop_column(name)
    for table in ('apple_pay_events', 'apple_pay_category_rules', 'apple_pay_mappings', 'apple_pay_integrations'):
        op.drop_table(table)
