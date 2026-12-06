import { environment } from '../../../environments/environment';
import { ImagemLivro, Livro } from '../models/livro.model';

export function imageUrl(caminho: string): string {
  if (/^(https?:|blob:|data:)/.test(caminho)) {
    return caminho;
  }
  return `${environment.apiUrl}${caminho.startsWith('/') ? '' : '/'}${caminho}`;
}

export function sortedImages(livro: Livro): ImagemLivro[] {
  return [...livro.Imagens].sort((a, b) => a.Ordem - b.Ordem);
}

export function coverUrl(livro: Livro): string | null {
  const first = sortedImages(livro)[0];
  return first ? imageUrl(first.Caminho) : null;
}
