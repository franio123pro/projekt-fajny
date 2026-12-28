/**
 * Zero-dependency WebAudio procedural ambient & surface-aware footstep synthesizer.
 */
export class AmbientAudio {
  private ctx: AudioContext | null = null;
  private enabled = false;
  private stepAccum = 0;

  public toggle(): boolean {
    this.enabled = !this.enabled;
    if (this.enabled && !this.ctx) {
      this.ctx = new AudioContext();
    }
    if (this.ctx && this.ctx.state === "suspended" && this.enabled) {
      this.ctx.resume();
    }
    return this.enabled;
  }

  public isEnabled(): boolean {
    return this.enabled;
  }

  public playDoorSound() {
    if (!this.enabled || !this.ctx) return;
    const now = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();
    osc.type = "triangle";
    osc.frequency.setValueAtTime(140, now);
    osc.frequency.exponentialRampToValueAtTime(75, now + 0.16);
    gain.gain.setValueAtTime(0.08, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.18);
    osc.connect(gain).connect(this.ctx.destination);
    osc.start(now);
    osc.stop(now + 0.19);
  }

  public updateFootsteps(dt: number, horizontalSpeed: number, isIndoors: boolean) {
    if (!this.enabled || !this.ctx || horizontalSpeed < 0.25) return;
    const stepPeriod = horizontalSpeed > 3.0 ? 0.34 : 0.54;
    this.stepAccum += dt;
    if (this.stepAccum >= stepPeriod) {
      this.stepAccum = 0;
      this.triggerStep(isIndoors);
    }
  }

  private triggerStep(isIndoors: boolean) {
    if (!this.ctx) return;
    const now = this.ctx.currentTime;
    const bufSize = Math.floor(this.ctx.sampleRate * 0.06);
    const buf = this.ctx.createBuffer(1, bufSize, this.ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < bufSize; i++) {
      data[i] = (Math.random() * 2 - 1) * Math.exp(-i / (bufSize * 0.25));
    }
    const src = this.ctx.createBufferSource();
    src.buffer = buf;

    const filter = this.ctx.createBiquadFilter();
    filter.type = "bandpass";
    filter.frequency.value = isIndoors ? 320 : 950; // hollow wood/marble vs outdoor cobble/gravel
    filter.Q.value = isIndoors ? 2.5 : 1.1;

    const gain = this.ctx.createGain();
    gain.gain.value = isIndoors ? 0.12 : 0.07;

    src.connect(filter).connect(gain).connect(this.ctx.destination);
    src.start(now);
  }
}
