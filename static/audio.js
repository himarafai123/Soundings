// Create the graph only after a user gesture. A shared master gain lets us
// fade a timer without overwriting the six individual channel settings.
export class Player {
  tracks = new Map();
  async play(channels) {
    if (!this.context) {
      this.context = new AudioContext();
      this.master = this.context.createGain();
      this.master.gain.value = 0;
      this.master.connect(this.context.destination);
    }
    const ctx = this.context;
    await ctx.resume();
    const pending = await Promise.allSettled(
      channels.map(async (channel) => {
        const { key, url } = channel.dataset;
        if (this.tracks.has(key)) return;
        const response = await fetch(url);
        if (!response.ok) throw new Error("Audio unavailable");
        const source = ctx.createBufferSource();
        source.buffer = await ctx.decodeAudioData(await response.arrayBuffer());
        source.loop = true;
        const gain = ctx.createGain();
        gain.gain.value = 0;
        source.connect(gain).connect(this.master);
        this.tracks.set(key, gain);
        this.volume(key, channel.querySelector("input").value);
        source.start();
      }),
    );
    if (pending.some((track) => track.status === "rejected"))
      throw new Error("Audio unavailable");
    this.fade(1);
  }
  volume(key, value) {
    this.tracks
      .get(key)
      ?.gain.setTargetAtTime(
        (0.34 * value) / 100,
        this.context.currentTime,
        0.025,
      );
  }
  fade(target) {
    if (this.master)
      this.master.gain.setTargetAtTime(target, this.context.currentTime, 0.08);
  }
  async pause() {
    this.fade(0);
    await new Promise((resolve) => setTimeout(resolve, 350));
    await this.context.suspend();
  }
}
