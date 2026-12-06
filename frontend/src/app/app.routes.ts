import { Routes } from '@angular/router';
import { guestGuard, panelHomeGuard, roleGuard } from './core/auth/auth.guards';

export const routes: Routes = [
  {
    path: 'login',
    canActivate: [guestGuard],
    title: 'Entrar · kogui',
    loadComponent: () => import('./features/auth/login/login.component').then((m) => m.LoginComponent),
  },
  {
    path: 'cadastro',
    canActivate: [guestGuard],
    title: 'Criar conta · kogui',
    loadComponent: () => import('./features/auth/register/register.component').then((m) => m.RegisterComponent),
  },
  {
    path: 'painel',
    canActivate: [roleGuard('ESCRITOR', 'BACKOFFICE')],
    loadComponent: () => import('./layouts/panel-layout/panel-layout.component').then((m) => m.PanelLayoutComponent),
    children: [
      { path: '', pathMatch: 'full', canActivate: [panelHomeGuard], children: [] },
      {
        path: 'livros',
        canActivate: [roleGuard('ESCRITOR')],
        title: 'Meus livros · kogui',
        loadComponent: () => import('./features/panel/my-books/my-books.component').then((m) => m.MyBooksComponent),
      },
      {
        path: 'livros/novo',
        canActivate: [roleGuard('ESCRITOR')],
        title: 'Novo livro · kogui',
        loadComponent: () => import('./features/panel/book-form/book-form.component').then((m) => m.BookFormComponent),
      },
      {
        path: 'livros/:id/editar',
        canActivate: [roleGuard('ESCRITOR', 'BACKOFFICE')],
        title: 'Editar livro · kogui',
        loadComponent: () => import('./features/panel/book-form/book-form.component').then((m) => m.BookFormComponent),
      },
      {
        path: 'publicacoes',
        canActivate: [roleGuard('BACKOFFICE')],
        title: 'Todas as publicações · kogui',
        loadComponent: () => import('./features/panel/all-books/all-books.component').then((m) => m.AllBooksComponent),
      },
      {
        path: 'escritores',
        canActivate: [roleGuard('BACKOFFICE')],
        title: 'Escritores · kogui',
        loadComponent: () => import('./features/panel/writers/writers.component').then((m) => m.WritersComponent),
      },
    ],
  },
  {
    path: '',
    loadComponent: () => import('./layouts/public-layout/public-layout.component').then((m) => m.PublicLayoutComponent),
    children: [
      {
        path: '',
        pathMatch: 'full',
        title: 'Catálogo · kogui',
        loadComponent: () => import('./features/catalog/catalog.component').then((m) => m.CatalogComponent),
      },
      {
        path: 'livros/:id',
        title: 'Livro · kogui',
        loadComponent: () =>
          import('./features/book-detail/book-detail.component').then((m) => m.BookDetailComponent),
      },
      {
        path: 'favoritos',
        canActivate: [roleGuard('LEITOR')],
        title: 'Meus favoritos · kogui',
        loadComponent: () => import('./features/favorites/favorites.component').then((m) => m.FavoritesComponent),
      },
      {
        path: 'acesso-negado',
        title: 'Acesso negado · kogui',
        loadComponent: () => import('./features/errors/forbidden/forbidden.component').then((m) => m.ForbiddenComponent),
      },
      {
        path: '**',
        title: 'Página não encontrada · kogui',
        loadComponent: () => import('./features/errors/not-found/not-found.component').then((m) => m.NotFoundComponent),
      },
    ],
  },
];
