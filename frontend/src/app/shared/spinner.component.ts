import { Component } from '@angular/core';

@Component({
  selector: 'kg-spinner',
  template: `<span class="spin" aria-hidden="true"></span>`,
  styles: `
    :host { display: inline-flex; }
    .spin {
      width: 14px;
      height: 14px;
      border: 2px solid currentColor;
      border-right-color: transparent;
      border-radius: 50%;
      animation: kg-spin .7s linear infinite;
    }
    @keyframes kg-spin { to { transform: rotate(360deg); } }
  `,
})
export class SpinnerComponent {}
