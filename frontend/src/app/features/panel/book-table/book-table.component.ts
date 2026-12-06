import { DatePipe } from '@angular/common';
import { Component, inject, input, output, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { parseApiError } from '../../../core/http/api-error';
import { coverUrl } from '../../../core/utils/book-utils';
import { BooksService } from '../../../core/services/books.service';
import { Livro } from '../../../core/models/livro.model';
import { ToastService } from '../../../core/feedback/toast.service';
import { SpinnerComponent } from '../../../shared/spinner/spinner.component';

@Component({
  selector: 'kg-book-table',
  imports: [RouterLink, DatePipe, SpinnerComponent],
  templateUrl: './book-table.component.html',
  styleUrl: './book-table.component.css',
})
export class BookTableComponent {
  private readonly books = inject(BooksService);
  private readonly toast = inject(ToastService);

  readonly livros = input.required<Livro[]>();
  readonly livroChange = output<Livro>();

  protected readonly pending = signal<ReadonlySet<number>>(new Set());

  protected cover(l: Livro): string | null {
    return coverUrl(l);
  }

  protected toggle(l: Livro): void {
    if (this.pending().has(l.IDLivro)) {
      return;
    }
    this.setPending(l.IDLivro, true);
    this.books.setVisibility(l.IDLivro, !l.Disponivel).subscribe({
      next: (updated) => {
        this.livroChange.emit(updated);
        this.toast.success(updated.Disponivel ? 'Livro disponível no catálogo.' : 'Livro ocultado do catálogo.');
        this.setPending(l.IDLivro, false);
      },
      error: (err: unknown) => {
        this.toast.error(parseApiError(err).message);
        this.setPending(l.IDLivro, false);
      },
    });
  }

  private setPending(id: number, on: boolean): void {
    this.pending.update((current) => {
      const next = new Set(current);
      if (on) {
        next.add(id);
      } else {
        next.delete(id);
      }
      return next;
    });
  }
}
