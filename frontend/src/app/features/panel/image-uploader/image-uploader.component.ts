import { Component, DestroyRef, computed, inject, input, model, signal } from '@angular/core';
import { MIN_IMAGENS } from '../../../core/models/livro.model';

/** Imagem na lista do formulario: ja salva no servidor ('existente') ou escolhida agora ('nova'). */
export type ImageItem =
  | { kind: 'existente'; key: string; id: number; url: string }
  | { kind: 'nova'; key: string; file: File; url: string };

const ACCEPTED_TYPES = ['image/png', 'image/jpeg', 'image/webp'];

/**
 * Gerenciador de imagens do livro: dropzone, pre-visualizacao, ordenacao (← / →),
 * remocao e contador do minimo. A lista fica no componente pai (two-way binding):
 *   <kg-image-uploader [(images)]="images" [erro]="mensagem" />
 */
@Component({
  selector: 'kg-image-uploader',
  templateUrl: './image-uploader.component.html',
  styleUrl: './image-uploader.component.css',
})
export class ImageUploaderComponent {
  /** Lista de imagens, na ordem de exibicao (a primeira e a capa). */
  readonly images = model<ImageItem[]>([]);
  /** Minimo de imagens exigido (a validacao definitiva e da API). */
  readonly minimo = input(MIN_IMAGENS);
  /** Mensagem de erro externa (ex.: validacao do envio ou retorno da API). */
  readonly erro = input<string | null>(null);

  protected readonly dragging = signal(false);
  protected readonly notice = signal<string | null>(null);
  protected readonly count = computed(() => this.images().length);
  protected readonly minReached = computed(() => this.count() >= this.minimo());

  private seq = 0;

  constructor() {
    // Libera as pre-visualizacoes (blob:) criadas neste componente.
    inject(DestroyRef).onDestroy(() => {
      for (const img of this.images()) {
        if (img.kind === 'nova') {
          URL.revokeObjectURL(img.url);
        }
      }
    });
  }

  protected onPick(event: Event): void {
    const input = event.target as HTMLInputElement;
    this.addFiles(Array.from(input.files ?? []));
    input.value = '';
  }

  protected onDragOver(event: DragEvent): void {
    event.preventDefault();
    this.dragging.set(true);
  }

  protected onDrop(event: DragEvent): void {
    event.preventDefault();
    this.dragging.set(false);
    this.addFiles(Array.from(event.dataTransfer?.files ?? []));
  }

  protected move(index: number, delta: -1 | 1): void {
    this.images.update((list) => {
      const target = index + delta;
      if (target < 0 || target >= list.length) {
        return list;
      }
      const copy = [...list];
      [copy[index], copy[target]] = [copy[target], copy[index]];
      return copy;
    });
  }

  protected remove(index: number): void {
    const item = this.images()[index];
    if (item?.kind === 'nova') {
      URL.revokeObjectURL(item.url);
    }
    this.images.update((list) => list.filter((_, i) => i !== index));
  }

  private addFiles(files: File[]): void {
    const accepted: ImageItem[] = [];
    let rejected = 0;
    for (const file of files) {
      if (ACCEPTED_TYPES.includes(file.type)) {
        accepted.push({ kind: 'nova', key: `n${++this.seq}`, file, url: URL.createObjectURL(file) });
      } else {
        rejected++;
      }
    }
    this.notice.set(rejected > 0 ? 'Alguns arquivos foram ignorados: use apenas PNG, JPG ou WebP.' : null);
    if (accepted.length) {
      this.images.update((list) => [...list, ...accepted]);
    }
  }
}
