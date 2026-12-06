import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { parseApiError } from '../../../core/http/api-error';
import { AuthService } from '../../../core/auth/auth.service';
import { imageUrl, sortedImages } from '../../../core/utils/book-utils';
import { BooksService } from '../../../core/services/books.service';
import { MIN_IMAGENS } from '../../../core/models/livro.model';
import { ToastService } from '../../../core/feedback/toast.service';
import { LIMITES, REGEX_EMAIL, mensagemDeErro } from '../../../core/utils/form-errors';
import { ListSkeletonComponent } from '../../../shared/skeletons/list-skeleton.component';
import { PageHeaderComponent } from '../../../shared/page-header/page-header.component';
import { SpinnerComponent } from '../../../shared/spinner/spinner.component';
import { ImageItem, ImageUploaderComponent } from '../image-uploader/image-uploader.component';

@Component({
  selector: 'kg-book-form',
  imports: [
    ReactiveFormsModule,
    RouterLink,
    ImageUploaderComponent,
    ListSkeletonComponent,
    PageHeaderComponent,
    SpinnerComponent,
  ],
  templateUrl: './book-form.component.html',
  styleUrl: './book-form.component.css',
})
export class BookFormComponent implements OnInit {
  private readonly fb = inject(FormBuilder);
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly books = inject(BooksService);
  private readonly auth = inject(AuthService);
  private readonly toast = inject(ToastService);

  protected readonly minImages = MIN_IMAGENS;
  protected readonly bookId: number | null = (() => {
    const raw = this.route.snapshot.paramMap.get('id');
    return raw === null ? null : Number(raw);
  })();
  protected readonly editing = this.bookId !== null;

  protected readonly form = this.fb.nonNullable.group({
    Nome: ['', [Validators.required, Validators.pattern(/\S/), Validators.maxLength(LIMITES.NomeLivro)]],
    Descricao: ['', [Validators.required, Validators.pattern(/\S/)]],
    Disponivel: [true],
  });

  protected readonly images = signal<ImageItem[]>([]);
  protected readonly count = computed(() => this.images().length);
  protected readonly minReached = computed(() => this.count() >= MIN_IMAGENS);

  protected readonly loading = signal(false);
  protected readonly loadError = signal<string | null>(null);
  protected readonly saving = signal(false);
  protected readonly submitted = signal(false);
  protected readonly generalError = signal<string | null>(null);
  protected readonly serverFields = signal<Record<string, string>>({});

  protected readonly imagesInvalid = computed(() => this.submitted() && !this.minReached());
  /** Erro mostrado dentro do gerenciador de imagens (validacao local ou retorno da API). */
  protected readonly erroImagens = computed(
    () =>
      this.serverFields()['Imagens'] ??
      (this.imagesInvalid() ? `Adicione pelo menos ${MIN_IMAGENS} imagens para continuar.` : null),
  );
  protected readonly listRoute = computed(() =>
    this.auth.role() === 'BACKOFFICE' ? '/painel/publicacoes' : '/painel/livros',
  );

  ngOnInit(): void {
    if (this.bookId === null) {
      return;
    }
    if (!Number.isInteger(this.bookId) || this.bookId <= 0) {
      this.loadError.set('O livro solicitado não existe.');
      return;
    }
    this.loading.set(true);
    this.books.get(this.bookId).subscribe({
      next: (l) => {
        const user = this.auth.user();
        if (user?.Perfil === 'ESCRITOR' && l.IDUsuario !== user.IDUsuario) {
          void this.router.navigate(['/acesso-negado']);
          return;
        }
        this.form.patchValue({ Nome: l.Nome, Descricao: l.Descricao, Disponivel: l.Disponivel });
        this.images.set(
          sortedImages(l).map(
            (i): ImageItem => ({
              kind: 'existente',
              key: `e${i.IDImagemLivro}`,
              id: i.IDImagemLivro,
              url: imageUrl(i.Caminho),
            }),
          ),
        );
        this.loading.set(false);
      },
      error: (err: unknown) => {
        const e = parseApiError(err);
        if (e.status === 403) {
          void this.router.navigate(['/acesso-negado']);
          return;
        }
        this.loadError.set(e.message);
        this.loading.set(false);
      },
    });
  }

  protected invalid(name: 'Nome' | 'Descricao'): boolean {
    const c = this.form.controls[name];
    return (c.invalid && (c.touched || this.submitted())) || !!this.serverFields()[name];
  }

  protected erro(campo: 'Nome' | 'Descricao', obrigatorio: string): string {
    return mensagemDeErro(this.form.controls[campo], obrigatorio);
  }

  // ----- envio -----

  protected submit(): void {
    this.submitted.set(true);
    this.generalError.set(null);
    this.serverFields.set({});
    if (this.form.invalid || !this.minReached()) {
      this.form.markAllAsTouched();
      return;
    }

    this.saving.set(true);
    const body = this.buildFormData();
    const request =
      this.bookId === null ? this.books.create(body) : this.books.update(this.bookId, body);

    request.subscribe({
      next: () => {
        this.toast.success(this.editing ? 'Alterações salvas.' : 'Livro publicado.');
        void this.router.navigateByUrl(this.listRoute());
      },
      error: (err: unknown) => {
        this.saving.set(false);
        const e = parseApiError(err);
        this.serverFields.set(e.fields);
        this.generalError.set(e.message);
      },
    });
  }

  private buildFormData(): FormData {
    const v = this.form.getRawValue();
    const fd = new FormData();
    fd.append('Nome', v.Nome.trim());
    fd.append('Descricao', v.Descricao.trim());
    fd.append('Disponivel', String(v.Disponivel));

    const ordem: string[] = [];
    let novas = 0;
    for (const img of this.images()) {
      if (img.kind === 'existente') {
        ordem.push(`existente:${img.id}`);
      } else {
        fd.append('Imagens', img.file, img.file.name);
        ordem.push(`nova:${novas++}`);
      }
    }
    fd.append('Ordem', JSON.stringify(ordem));
    return fd;
  }
}
