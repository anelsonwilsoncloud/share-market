import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';
import { FormArray, FormBuilder, FormControl, ReactiveFormsModule, Validators } from '@angular/forms';
import { Action } from '../../models';

@Component({
  selector: 'app-ticker-form',
  standalone: true,
  imports: [ReactiveFormsModule],
  templateUrl: './ticker-form.component.html',
})
export class TickerFormComponent implements OnInit {
  @Input() isLoading = false;
  @Output() submitted = new EventEmitter<{ tickers: string[]; action: Action }>();

  form = this.fb.group({
    tickers: this.fb.array([
      this.fb.control('', [Validators.required, Validators.maxLength(10)]),
    ]),
    action: this.fb.control<Action>('BUY'),
  });

  constructor(private fb: FormBuilder) {}

  ngOnInit(): void {}

  get tickers(): FormArray {
    return this.form.get('tickers') as FormArray;
  }

  get selectedAction(): Action {
    return this.form.get('action')?.value as Action;
  }

  getControl(i: number): FormControl {
    return this.tickers.at(i) as FormControl;
  }

  setAction(action: Action): void {
    this.form.get('action')?.setValue(action);
  }

  addTicker(): void {
    this.tickers.push(this.fb.control('', [Validators.required, Validators.maxLength(10)]));
  }

  removeTicker(index: number): void {
    if (this.tickers.length > 1) {
      this.tickers.removeAt(index);
    }
  }

  hasTickerErrors(): boolean {
    return this.tickers.controls.some(c => c.invalid && c.touched);
  }

  onSubmit(): void {
    this.form.markAllAsTouched();
    if (this.form.invalid) return;

    const tickers = this.tickers.controls.map(c => (c.value as string).toUpperCase().trim());
    const action = this.selectedAction;
    this.submitted.emit({ tickers, action });
  }
}

