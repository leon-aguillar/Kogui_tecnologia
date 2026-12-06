import { Perfil } from '../models/usuario.model';

export const PROFILE_LABEL: Record<Perfil, string> = {
  LEITOR: 'Leitor',
  ESCRITOR: 'Escritor',
  BACKOFFICE: 'BackOffice',
};

export const PROFILE_BADGE: Record<Perfil, string> = {
  LEITOR: 'kg-badge-neutral',
  ESCRITOR: 'kg-badge-info',
  BACKOFFICE: 'kg-badge-dark',
};
