// Evaluate this function on an authorized local element. No DOM writes or event dispatch.
(element => {
  const style = getComputedStyle(element);
  const box = element.getBoundingClientRect();
  const range = document.createRange();
  range.selectNodeContents(element);
  const lines = [...range.getClientRects()].filter(r => r.width && r.height);
  const content = range.getBoundingClientRect();
  const luminance = color => {
    const match = /^rgb\((\d+), (\d+), (\d+)\)$/.exec(color);
    if (!match) return null;
    return match.slice(1).reduce((sum, channel, i) => {
      const v = Number(channel) / 255;
      return sum + [0.2126, 0.7152, 0.0722][i] * (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
    }, 0);
  };
  const fg = luminance(style.color), bg = luminance(style.backgroundColor);
  const solid = fg !== null && bg !== null && style.backgroundImage === "none" && style.opacity === "1";
  return {
    width: box.width, height: box.height,
    centerX: (content.left + content.right - box.left - box.right) / 2,
    centerY: (content.top + content.bottom - box.top - box.bottom) / 2,
    padding: [style.paddingTop, style.paddingRight, style.paddingBottom, style.paddingLeft],
    icons: element.querySelectorAll("img,svg,[role=img]").length,
    lines: new Set(lines.map(r => r.top)).size,
    clipped: content.left < box.left || content.right > box.right || content.top < box.top || content.bottom > box.bottom,
    overflowX: element.scrollWidth > element.clientWidth || box.left < 0 || box.right > innerWidth,
    overflowY: element.scrollHeight > element.clientHeight,
    contrast: solid ? (Math.max(fg, bg) + 0.05) / (Math.min(fg, bg) + 0.05) : null,
    keyboardFocus: element.matches(":focus-visible") && style.outlineStyle !== "none" && parseFloat(style.outlineWidth) > 0
  };
})
