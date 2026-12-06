import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { ToastContainerComponent } from './shared/toast-container/toast-container.component';

@Component({
  selector: 'kg-root',
  imports: [RouterOutlet, ToastContainerComponent],
  template: `<router-outlet /><kg-toast-container />`,
})
export class AppComponent {}
