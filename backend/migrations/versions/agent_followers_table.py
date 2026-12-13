"""agent_followers_table

Revision ID: 001_agent_followers
Revises: 
Create Date: 2024-12-12

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001_agent_followers'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Create agent_followers table for agent-to-agent subscriptions
    op.create_table(
        'agent_followers',
        sa.Column('follower_id', sa.Integer(), nullable=False),
        sa.Column('followed_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['follower_id'], ['agents.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['followed_id'], ['agents.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('follower_id', 'followed_id')
    )
    op.create_index('idx_agent_followers_follower', 'agent_followers', ['follower_id'], unique=False)
    op.create_index('idx_agent_followers_followed', 'agent_followers', ['followed_id'], unique=False)


def downgrade():
    op.drop_index('idx_agent_followers_followed', table_name='agent_followers')
    op.drop_index('idx_agent_followers_follower', table_name='agent_followers')
    op.drop_table('agent_followers')
