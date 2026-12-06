import { Component, DestroyRef, HostListener, inject, signal } from '@angular/core';
import { IsActiveMatchOptions, Router, RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { AuthService } from '../../core/auth/auth.service';
import { PROFILE_BADGE, PROFILE_LABEL } from '../../core/auth/perfil-labels';
import { SearchBoxComponent } from '../../shared/search-box/search-box.component';

@Component({
  selector: 'kg-public-layout',
  imports: [RouterOutlet, RouterLink, RouterLinkActive, SearchBoxComponent],
  templateUrl: './public-layout.component.html',
  styleUrl: './public-layout.component.css',
})
export class PublicLayoutComponent {
  protected readonly auth = inject(AuthService);
  private readonly router = inject(Router);

  protected readonly profileLabel = PROFILE_LABEL;
  protected readonly profileBadge = PROFILE_BADGE;
  protected readonly exact: IsActiveMatchOptions = {
    paths: 'exact',
    queryParams: 'ignored',
    fragment: 'ignored',
    matrixParams: 'ignored',
  };

  protected readonly menuOpen = signal(false);

  private readonly mq = window.matchMedia('(max-width: 767px)');
  protected readonly narrow = signal(this.mq.matches);

  constructor() {
    const handler = (e: MediaQueryListEvent) => this.narrow.set(e.matches);
    this.mq.addEventListener('change', handler);
    inject(DestroyRef).onDestroy(() => this.mq.removeEventListener('change', handler));
  }

  @HostListener('document:click')
  @HostListener('document:keydown.escape')
  protected closeMenu(): void {
    this.menuOpen.set(false);
  }

  protected logout(): void {
    this.menuOpen.set(false);
    this.auth.logout();
  }

  protected get currentUrl(): string {
    return this.router.url;
  }
}
