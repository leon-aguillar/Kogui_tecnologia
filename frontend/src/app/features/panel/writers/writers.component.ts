import { DatePipe } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { Subject, catchError, of, startWith, switchMap, tap } from 'rxjs';
import { parseApiError } from '../../../core/http/api-error';
import { Usuario } from '../../../core/models/usuario.model';
import { ToastService } from '../../../core/feedback/toast.service';
import { WritersService } from '../../../core/services/writers.service';
import { EmptyStateComponent } from '../../../shared/empty-state/empty-state.component';
import { ListSkeletonComponent } from '../../../shared/skeletons/list-skeleton.component';
import { ModalComponent } from '../../../shared/modal/modal.component';
import { PageHeaderComponent } from '../../../shared/page-header/page-header.component';
import { PaginationComponent } from '../../../shared/pagination/pagination.component';
import { SpinnerComponent } from '../../../shared/spinner/spinner.component';
import { LIMITES, REGEX_EMAIL, mensagemDeErro } from '../../../core/utils/form-errors';

type Field = 'Nome' | 'Email' | 'Login' | 'Senha';

@Component({
  selector: 'kg-writers',
  imports: [
    DatePipe,
    ReactiveFormsModule,
    EmptyStateComponent,
    ListSkeletonComponent,
    ModalComponent,
    PageHeaderComponent,
    PaginationComponent,
    SpinnerComponent,
  ],
  templateUrl: './writers.component.html',
  styleUrl: '../panel-page.css',
})
export class WritersComponent {
  private readonly fb = inject(FormBuilder);
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly writers = inject(WritersService);
  private readonly toast = inject(ToastService);

  protected readonly pageSize = 10;
  protected readonly items = signal<Usuario[]>([]);
  protected readonly total = signal(0);
  protected readonly page = signal(1);
  protected readonly loading = signal(true);
  protected readonly error = signal<string | null>(null);

  protected readonly modalOpen = signal(false);
  protected readonly saving = signal(false);
  protected readonly submitted = signal(false);
  protected readonly formError = signal<string | null>(null);
  protected readonly serverFields = signal<Record<string, string>>({});

  protected readonly form = this.fb.nonNullable.group({
    Nome: ['', [Validators.required, Validators.pattern(/\S/), Validators.maxLength(LIMITES.Nome)]],
    Email: ['', [Validators.required, Validators.pattern(REGEX_EMAIL), Validators.maxLength(LIMITES.Email)]],
    Login: ['', [Validators.required, Validators.pattern(/\S/), Validators.maxLength(LIMITES.Login)]],
    Senha: ['', [Validators.required, Validators.minLength(LIMITES.SenhaMin), Validators.maxLength(LIMITES.SenhaMax)]],
  });

  private readonly load$ = new Subject<void>();

  constructor() {
    this.load$
      .pipe(
        startWith(undefined),
        tap(() => {
          this.loading.set(true);
          this.error.set(null);
        }),
        switchMap(() =>
          this.writers.list(this.page(), this.pageSize).pipe(
            catchError((err: unknown) => {
              this.error.set(parseApiError(err).message);
              return of(null);
            }),
          ),
        ),
        takeUntilDestroyed(),
      )
      .subscribe((res) => {
        this.loading.set(false);
        this.items.set(res?.items ?? []);
        this.total.set(res?.total ?? 0);
      });

    this.route.queryParamMap.pipe(takeUntilDestroyed()).subscribe((params) => {
      if (params.get('novo')) {
        this.openModal(false);
      } else {
        this.modalOpen.set(false);
      }
    });
  }

  protected invalid(name: Field): boolean {
    const c = this.form.controls[name];
    return (c.invalid && (c.touched || this.submitted())) || !!this.serverFields()[name];
  }

  protected erro(campo: Field, obrigatorio: string): string {
    return mensagemDeErro(this.form.controls[campo], obrigatorio);
  }

  protected openModal(syncUrl = true): void {
    this.form.reset({ Nome: '', Email: '', Login: '', Senha: '' });
    this.submitted.set(false);
    this.formError.set(null);
    this.serverFields.set({});
    this.modalOpen.set(true);
    if (syncUrl) {
      void this.router.navigate([], { relativeTo: this.route, queryParams: { novo: 1 }, replaceUrl: true });
    }
  }

  protected closeModal(): void {
    this.modalOpen.set(false);
    if (this.route.snapshot.queryParamMap.has('novo')) {
      void this.router.navigate([], { relativeTo: this.route, queryParams: { novo: null }, replaceUrl: true });
    }
  }

  protected submit(): void {
    this.submitted.set(true);
    this.formError.set(null);
    this.serverFields.set({});
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }
    const v = this.form.getRawValue();
    this.saving.set(true);
    this.writers
      .create({ Nome: v.Nome.trim(), Email: v.Email.trim(), Login: v.Login.trim(), Senha: v.Senha })
      .subscribe({
        next: () => {
          this.saving.set(false);
          this.toast.success('Escritor cadastrado.');
          this.closeModal();
          this.page.set(1);
          this.load$.next();
        },
        error: (err: unknown) => {
          this.saving.set(false);
          const e = parseApiError(err);
          this.serverFields.set(e.fields);
          this.formError.set(e.message);
        },
      });
  }

  protected reload(): void {
    this.load$.next();
  }

  protected onPage(p: number): void {
    this.page.set(p);
    this.load$.next();
  }
}
