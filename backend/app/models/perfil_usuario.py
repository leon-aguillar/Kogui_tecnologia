"""Enum PerfilUsuario do UML."""
import enum


class PerfilUsuario(str, enum.Enum):
    LEITOR = "LEITOR"
    ESCRITOR = "ESCRITOR"
    BACKOFFICE = "BACKOFFICE"
