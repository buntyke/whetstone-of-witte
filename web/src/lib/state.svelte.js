// Shared UI state: the level shown in the header, and a short level-up notice.
export const ui = $state({
  level: null,
  levelUp: null,
  setLevel(l) {
    if (this.level && l.level > this.level.level) {
      this.levelUp = l;
      setTimeout(() => (this.levelUp = null), 4000);
    }
    this.level = l;
  }
});
