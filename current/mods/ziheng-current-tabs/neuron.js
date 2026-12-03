import { div, image } from "gpui-kit";
import { settings, shared } from "herdr";

export const NEURON_LABELS = { working: "运行中", blocked: "待处理", done: "已完成", idle: "就绪", unknown: "状态未知" };

export function neuronState(status) {
  if (status === "error") return "blocked";
  return Object.hasOwn(NEURON_LABELS, status) ? status : "unknown";
}

export function neuronStatus(status, { size = 24, animate = true } = {}) {
  const state = neuronState(status);
  const appearance = settings().dark === false ? "light" : "dark";
  const moving = animate && !shared("neuron.motionPaused") && (state === "working" || state === "blocked");
  const path = `mods/ziheng-current-status/media/${appearance}-${state}.${moving ? "webp" : "png"}`;
  return div().w(size).h(size).flex_none()
    .accessibility_label(NEURON_LABELS[state]).tooltip(NEURON_LABELS[state])
    .child(image(path).w(size).h(size));
}
