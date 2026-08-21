"""Initial database schema migration covering all 15 models

Revision ID: 001_initial_migration
Revises: 
Create Date: 2026-08-21 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '001_initial_migration'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    # 1. farmers
    op.create_table(
        'farmers',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('farmer_id', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=False),
        sa.Column('district', sa.String(length=100), nullable=False),
        sa.Column('mandal', sa.String(length=100), nullable=False),
        sa.Column('village', sa.String(length=100), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_farmers_id', 'farmers', ['id'], unique=False)
    op.create_index('ix_farmers_farmer_id', 'farmers', ['farmer_id'], unique=True)
    op.create_index('ix_farmers_phone', 'farmers', ['phone'], unique=True)

    # 2. claims
    op.create_table(
        'claims',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('claim_id', sa.String(length=50), nullable=False),
        sa.Column('farmer_id', sa.String(length=50), sa.ForeignKey('farmers.farmer_id'), nullable=False),
        sa.Column('crop', sa.String(length=50), nullable=False),
        sa.Column('damage_type', sa.String(length=50), nullable=False),
        sa.Column('cultivated_area_acres', sa.Float(), nullable=False),
        sa.Column('loss_date', sa.String(length=20), nullable=False),
        sa.Column('survey_number', sa.String(length=50), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False, server_default='REGISTERED'),
        sa.Column('channel', sa.String(length=20), nullable=False, server_default='WEB'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_claims_id', 'claims', ['id'], unique=False)
    op.create_index('ix_claims_claim_id', 'claims', ['claim_id'], unique=True)
    op.create_index('ix_claims_farmer_id', 'claims', ['farmer_id'], unique=False)

    # 3. field_boundaries
    op.create_table(
        'field_boundaries',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('claim_id', sa.String(length=50), sa.ForeignKey('claims.claim_id'), nullable=False),
        sa.Column('geometry_json', sa.Text(), nullable=False),
        sa.Column('area_acres', sa.Float(), nullable=False),
        sa.Column('bbox_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_field_boundaries_id', 'field_boundaries', ['id'], unique=False)
    op.create_index('ix_field_boundaries_claim_id', 'field_boundaries', ['claim_id'], unique=True)

    # 4. satellite_images
    op.create_table(
        'satellite_images',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('claim_id', sa.String(length=50), sa.ForeignKey('claims.claim_id'), nullable=False),
        sa.Column('constellation', sa.String(length=50), nullable=False),
        sa.Column('scene_id', sa.String(length=100), nullable=False),
        sa.Column('acquisition_date', sa.String(length=20), nullable=False),
        sa.Column('cloud_cover', sa.Float(), nullable=True),
        sa.Column('image_type', sa.String(length=20), nullable=False),
        sa.Column('tile_path', sa.String(length=255), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_satellite_images_id', 'satellite_images', ['id'], unique=False)
    op.create_index('ix_satellite_images_claim_id', 'satellite_images', ['claim_id'], unique=False)

    # 5. satellite_analyses
    op.create_table(
        'satellite_analyses',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('claim_id', sa.String(length=50), sa.ForeignKey('claims.claim_id'), nullable=False),
        sa.Column('analysis_type', sa.String(length=50), nullable=False),
        sa.Column('before_value', sa.Float(), nullable=True),
        sa.Column('after_value', sa.Float(), nullable=True),
        sa.Column('delta_value', sa.Float(), nullable=True),
        sa.Column('loss_percentage', sa.Float(), nullable=True),
        sa.Column('flood_area_acres', sa.Float(), nullable=True),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_satellite_analyses_id', 'satellite_analyses', ['id'], unique=False)
    op.create_index('ix_satellite_analyses_claim_id', 'satellite_analyses', ['claim_id'], unique=False)

    # 6. ai_assessments
    op.create_table(
        'ai_assessments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('claim_id', sa.String(length=50), sa.ForeignKey('claims.claim_id'), nullable=False),
        sa.Column('model_name', sa.String(length=50), nullable=False),
        sa.Column('summary', sa.Text(), nullable=False),
        sa.Column('confidence_score', sa.Float(), nullable=False),
        sa.Column('damage_severity_assessment', sa.String(length=50), nullable=False),
        sa.Column('key_observations_json', sa.Text(), nullable=True),
        sa.Column('disclaimer', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_ai_assessments_id', 'ai_assessments', ['id'], unique=False)
    op.create_index('ix_ai_assessments_claim_id', 'ai_assessments', ['claim_id'], unique=True)

    # 7. drone_verifications
    op.create_table(
        'drone_verifications',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('claim_id', sa.String(length=50), sa.ForeignKey('claims.claim_id'), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False, server_default='REQUESTED'),
        sa.Column('requested_at', sa.DateTime(), nullable=True),
        sa.Column('requested_by', sa.String(length=100), nullable=False, server_default='District Agricultural Officer'),
        sa.Column('priority', sa.String(length=20), nullable=False, server_default='MEDIUM'),
        sa.Column('reason', sa.Text(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_drone_verifications_id', 'drone_verifications', ['id'], unique=False)
    op.create_index('ix_drone_verifications_claim_id', 'drone_verifications', ['claim_id'], unique=True)

    # 8. drone_images
    op.create_table(
        'drone_images',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('claim_id', sa.String(length=50), sa.ForeignKey('claims.claim_id'), nullable=False),
        sa.Column('filename', sa.String(length=255), nullable=False),
        sa.Column('file_path', sa.String(length=500), nullable=False),
        sa.Column('file_size_bytes', sa.Integer(), nullable=False),
        sa.Column('is_orthomosaic', sa.Boolean(), nullable=False, server_default='0'),
        sa.Column('is_georeferenced', sa.Boolean(), nullable=False, server_default='0'),
        sa.Column('latitude', sa.Float(), nullable=True),
        sa.Column('longitude', sa.Float(), nullable=True),
        sa.Column('altitude_meters', sa.Float(), nullable=True),
        sa.Column('capture_date', sa.String(length=50), nullable=True),
        sa.Column('resolution_cm_per_px', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_drone_images_id', 'drone_images', ['id'], unique=False)
    op.create_index('ix_drone_images_claim_id', 'drone_images', ['claim_id'], unique=False)

    # 9. drone_analyses
    op.create_table(
        'drone_analyses',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('claim_id', sa.String(length=50), sa.ForeignKey('claims.claim_id'), nullable=False),
        sa.Column('drone_image_id', sa.Integer(), sa.ForeignKey('drone_images.id'), nullable=True),
        sa.Column('vegetation_index_type', sa.String(length=50), nullable=False, server_default='ExG'),
        sa.Column('mean_vegetation_index', sa.Float(), nullable=False),
        sa.Column('damaged_area_acres', sa.Float(), nullable=False),
        sa.Column('damaged_area_percentage', sa.Float(), nullable=False),
        sa.Column('summary', sa.Text(), nullable=False),
        sa.Column('resolution_cm', sa.Float(), nullable=False, server_default='5.0'),
        sa.Column('field_overlap_verified', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_drone_analyses_id', 'drone_analyses', ['id'], unique=False)
    op.create_index('ix_drone_analyses_claim_id', 'drone_analyses', ['claim_id'], unique=True)

    # 10. insurance_policies
    op.create_table(
        'insurance_policies',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('policy_id', sa.String(length=50), nullable=False),
        sa.Column('policy_name', sa.String(length=150), nullable=False),
        sa.Column('crop', sa.String(length=50), nullable=False),
        sa.Column('district', sa.String(length=100), nullable=False),
        sa.Column('sum_insured_per_acre', sa.Float(), nullable=False),
        sa.Column('max_coverage_limit', sa.Float(), nullable=False),
        sa.Column('minimum_loss_threshold_percent', sa.Float(), nullable=False, server_default='20.0'),
        sa.Column('coverage_percentage', sa.Float(), nullable=False, server_default='100.0'),
        sa.Column('season', sa.String(length=50), nullable=False, server_default='Kharif 2026'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_insurance_policies_id', 'insurance_policies', ['id'], unique=False)
    op.create_index('ix_insurance_policies_policy_id', 'insurance_policies', ['policy_id'], unique=True)

    # 11. officer_verifications
    op.create_table(
        'officer_verifications',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('claim_id', sa.String(length=50), sa.ForeignKey('claims.claim_id'), nullable=False),
        sa.Column('officer_id', sa.String(length=50), nullable=False, server_default='OFFICER-AP-001'),
        sa.Column('officer_name', sa.String(length=100), nullable=False, server_default='District Agricultural Officer'),
        sa.Column('verified_affected_area_acres', sa.Float(), nullable=False),
        sa.Column('verified_damage_percent', sa.Float(), nullable=False),
        sa.Column('verification_method', sa.String(length=100), nullable=False, server_default='SATELLITE_DRONE_FIELD'),
        sa.Column('remarks', sa.Text(), nullable=True),
        sa.Column('verified_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_officer_verifications_id', 'officer_verifications', ['id'], unique=False)
    op.create_index('ix_officer_verifications_claim_id', 'officer_verifications', ['claim_id'], unique=True)

    # 12. payout_calculations
    op.create_table(
        'payout_calculations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('claim_id', sa.String(length=50), sa.ForeignKey('claims.claim_id'), nullable=False),
        sa.Column('policy_id', sa.String(length=50), sa.ForeignKey('insurance_policies.policy_id'), nullable=False),
        sa.Column('insured_area_acres', sa.Float(), nullable=False),
        sa.Column('verified_affected_area_acres', sa.Float(), nullable=False),
        sa.Column('verified_damage_percent', sa.Float(), nullable=False),
        sa.Column('sum_insured_per_acre', sa.Float(), nullable=False),
        sa.Column('insured_amount', sa.Float(), nullable=False),
        sa.Column('estimated_eligible_loss', sa.Float(), nullable=False),
        sa.Column('estimated_payout', sa.Float(), nullable=False),
        sa.Column('currency', sa.String(length=10), nullable=False, server_default='INR'),
        sa.Column('calculation_version', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('calculation_status', sa.String(length=50), nullable=False, server_default='PAYOUT_CALCULATED'),
        sa.Column('breakdown_json', sa.Text(), nullable=True),
        sa.Column('approved_by', sa.String(length=100), nullable=True),
        sa.Column('approved_at', sa.DateTime(), nullable=True),
        sa.Column('approval_remarks', sa.Text(), nullable=True),
        sa.Column('calculated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_payout_calculations_id', 'payout_calculations', ['id'], unique=False)
    op.create_index('ix_payout_calculations_claim_id', 'payout_calculations', ['claim_id'], unique=True)

    # 13. claim_audit_events
    op.create_table(
        'claim_audit_events',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('claim_id', sa.String(length=50), sa.ForeignKey('claims.claim_id'), nullable=False),
        sa.Column('actor_id', sa.String(length=50), nullable=False, server_default='OFFICER-AP-001'),
        sa.Column('actor_role', sa.String(length=50), nullable=False, server_default='AGRICULTURAL_OFFICER'),
        sa.Column('action', sa.String(length=100), nullable=False),
        sa.Column('previous_status', sa.String(length=50), nullable=True),
        sa.Column('new_status', sa.String(length=50), nullable=True),
        sa.Column('calculation_version', sa.Integer(), nullable=True),
        sa.Column('details_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_claim_audit_events_id', 'claim_audit_events', ['id'], unique=False)
    op.create_index('ix_claim_audit_events_claim_id', 'claim_audit_events', ['claim_id'], unique=False)

    # 14. users
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=True),
        sa.Column('email', sa.String(length=100), nullable=True),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('role', sa.String(length=50), nullable=False, server_default='FARMER'),
        sa.Column('farmer_id', sa.String(length=50), sa.ForeignKey('farmers.farmer_id'), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_users_id', 'users', ['id'], unique=False)
    op.create_index('ix_users_user_id', 'users', ['user_id'], unique=True)
    op.create_index('ix_users_phone', 'users', ['phone'], unique=False)
    op.create_index('ix_users_email', 'users', ['email'], unique=False)

    # 15. payment_transactions
    op.create_table(
        'payment_transactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('payment_id', sa.String(length=50), nullable=False),
        sa.Column('claim_id', sa.String(length=50), sa.ForeignKey('claims.claim_id'), nullable=False),
        sa.Column('farmer_id', sa.String(length=50), sa.ForeignKey('farmers.farmer_id'), nullable=False),
        sa.Column('payout_calculation_id', sa.Integer(), sa.ForeignKey('payout_calculations.id'), nullable=False),
        sa.Column('amount', sa.Float(), nullable=False),
        sa.Column('currency', sa.String(length=10), nullable=False, server_default='INR'),
        sa.Column('status', sa.String(length=50), nullable=False, server_default='PAYMENT_PENDING'),
        sa.Column('payment_method', sa.String(length=100), nullable=False, server_default='SIMULATED_DIRECT_BENEFIT_TRANSFER'),
        sa.Column('payment_provider', sa.String(length=50), nullable=False, server_default='MOCK_GATEWAY'),
        sa.Column('provider_reference', sa.String(length=100), nullable=True),
        sa.Column('transaction_reference', sa.String(length=100), nullable=True),
        sa.Column('initiated_at', sa.DateTime(), nullable=True),
        sa.Column('processed_at', sa.DateTime(), nullable=True),
        sa.Column('failure_reason', sa.Text(), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_payment_transactions_id', 'payment_transactions', ['id'], unique=False)
    op.create_index('ix_payment_transactions_payment_id', 'payment_transactions', ['payment_id'], unique=True)
    op.create_index('ix_payment_transactions_claim_id', 'payment_transactions', ['claim_id'], unique=False)

def downgrade() -> None:
    op.drop_table('payment_transactions')
    op.drop_table('users')
    op.drop_table('claim_audit_events')
    op.drop_table('payout_calculations')
    op.drop_table('officer_verifications')
    op.drop_table('insurance_policies')
    op.drop_table('drone_analyses')
    op.drop_table('drone_images')
    op.drop_table('drone_verifications')
    op.drop_table('ai_assessments')
    op.drop_table('satellite_analyses')
    op.drop_table('satellite_images')
    op.drop_table('field_boundaries')
    op.drop_table('claims')
    op.drop_table('farmers')
