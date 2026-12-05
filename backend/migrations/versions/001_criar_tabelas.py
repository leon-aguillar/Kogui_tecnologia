"""criar tabelas Usuario, Livro, ImagemLivro e Favorito

Revision ID: 001
Revises:
Create Date: 2026-12-04
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "Usuario",
        sa.Column("IDUsuario", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("Nome", sa.String(length=150), nullable=False),
        sa.Column("Email", sa.String(length=255), nullable=False),
        sa.Column("Login", sa.String(length=50), nullable=False),
        sa.Column("SenhaHash", sa.String(length=255), nullable=False),
        sa.Column("Perfil", sa.String(length=20), nullable=False),
        sa.Column("Ativo", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column(
            "CriadoEm",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.CheckConstraint(
            "\"Perfil\" IN ('LEITOR', 'ESCRITOR', 'BACKOFFICE')",
            name="ck_Usuario_perfil_valido",
        ),
        sa.PrimaryKeyConstraint("IDUsuario", name="pk_Usuario"),
        sa.UniqueConstraint("Email", name="uq_Usuario_Email"),
        sa.UniqueConstraint("Login", name="uq_Usuario_Login"),
    )

    op.create_table(
        "Livro",
        sa.Column("IDLivro", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("Nome", sa.String(length=255), nullable=False),
        sa.Column("Descricao", sa.Text(), nullable=False),
        sa.Column("Disponivel", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("IDUsuario", sa.Integer(), nullable=False),
        sa.Column(
            "CriadoEm",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "AtualizadoEm",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["IDUsuario"],
            ["Usuario.IDUsuario"],
            name="fk_Livro_IDUsuario_Usuario",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("IDLivro", name="pk_Livro"),
    )
    op.create_index("ix_Livro_IDUsuario", "Livro", ["IDUsuario"], unique=False)

    op.create_table(
        "ImagemLivro",
        sa.Column("IDImagemLivro", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("IDLivro", sa.Integer(), nullable=False),
        sa.Column("Caminho", sa.String(length=500), nullable=False),
        sa.Column("Ordem", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["IDLivro"],
            ["Livro.IDLivro"],
            name="fk_ImagemLivro_IDLivro_Livro",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("IDImagemLivro", name="pk_ImagemLivro"),
    )
    op.create_index("ix_ImagemLivro_IDLivro", "ImagemLivro", ["IDLivro"], unique=False)

    op.create_table(
        "Favorito",
        sa.Column("IDUsuario", sa.Integer(), nullable=False),
        sa.Column("IDLivro", sa.Integer(), nullable=False),
        sa.Column(
            "CriadoEm",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["IDUsuario"],
            ["Usuario.IDUsuario"],
            name="fk_Favorito_IDUsuario_Usuario",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["IDLivro"],
            ["Livro.IDLivro"],
            name="fk_Favorito_IDLivro_Livro",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("IDUsuario", "IDLivro", name="pk_Favorito"),
    )
    op.create_index("ix_Favorito_IDLivro", "Favorito", ["IDLivro"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_Favorito_IDLivro", table_name="Favorito")
    op.drop_table("Favorito")
    op.drop_index("ix_ImagemLivro_IDLivro", table_name="ImagemLivro")
    op.drop_table("ImagemLivro")
    op.drop_index("ix_Livro_IDUsuario", table_name="Livro")
    op.drop_table("Livro")
    op.drop_table("Usuario")
