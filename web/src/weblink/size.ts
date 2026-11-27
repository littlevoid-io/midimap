// The size the page painted at, for the host that renders it: two animation frames after each resize (the second
// runs once a frame at the new size was painted), and again on each claim. Each resize also repaints the whole page
// (`repaint.ts`), so a browser that would stall with an empty texture paints. The host compares the size with the
// resolution it set: a browser that stalls at an older size reports none.
import { repaint } from './repaint'

export interface Painted {
  width: number
  height: number
  ratio: number
}

export class SizeWatch {
  private frame = 0

  // `report` gets the size in CSS pixels and the device pixel ratio.
  constructor(private readonly report: (size: Painted) => void) {
    addEventListener('resize', this.resized)
  }

  resend(): void {
    this.schedule()
  }

  stop(): void {
    removeEventListener('resize', this.resized)
    cancelAnimationFrame(this.frame)
  }

  private resized = (): void => {
    repaint()
    this.schedule()
  }

  private schedule(): void {
    cancelAnimationFrame(this.frame)
    this.frame = requestAnimationFrame(() => (this.frame = requestAnimationFrame(this.send)))
  }

  private send = (): void => this.report({ width: innerWidth, height: innerHeight, ratio: devicePixelRatio })
}
