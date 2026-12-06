import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { switchMap } from 'rxjs';
import { parseApiError } from '../../../core/http/api-error';
import { AuthService } from '../../../core/auth/auth.service';
import { ToastService } from '../../../core/feedback/toast.service';
import { SpinnerComponent } from '../../../shared/spinner/spinner.component';

type Field = 'Nome' | 'Email' | 'Login' | 'Senha';

@Component({
  selector: 'kg-register',
  imports: [ReactiveFormsModule, RouterLink, SpinnerComponent],
  templateUrl: './register.component.html',
  styleUrl: '../auth.css',
})
export class RegisterComponent {
  private readonly fb = inject(FormBuilder);
  private readonly auth = inject(AuthService);
  private readonly router = inject(Router);
  private readonly toast = inject(ToastService);

  protected readonly form = this.fb.nonNullable.group({
    Nome: ['', [Validators.required, Validators.pattern(/\S/)]],
    Email: ['', [Validators.required, Validators.email]],
    Login: ['', [Validators.required, Validators.pattern(/\S/)]],
    Senha: ['', [Validators.required]],
  });
  protected readonly submitted = signal(false);
  protected readonly saving = signal(false);
  protected readonly error = signal<string | null>(null);
  protected readonly serverFields = signal<Record<string, string>>({});

  protected invalid(name: Field): boolean {
    const c = this.form.controls[name];
    return (c.invalid && (c.touched || this.submitted())) || !!this.serverFields()[name];
  }

  protected submit(): void {
    this.submitted.set(true);
    this.error.set(null);
    this.serverFields.set({});
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }
    const v = this.form.getRawValue();
    const payload = { Nome: v.Nome.trim(), Email: v.Email.trim(), Login: v.Login.trim(), Senha: v.Senha };
    this.saving.set(true);
    this.auth
      .register(payload)
      .pipe(switchMap(() => this.auth.login(payload.Login, payload.Senha)))
      .subscribe({
        next: (res) => {
          this.toast.success('Conta criada com sucesso.');
          void this.router.navigateByUrl(this.auth.homeFor(res.usuario.Perfil));
        },
        error: (err: unknown) => {
          this.saving.set(false);
          const e = parseApiError(err);
          this.serverFields.set(e.fields);
          this.error.set(e.message);
        },
      });
  }
}
