import { View, div } from "gpui-kit";
import { v_flex, h_flex } from "gpui-base";
import { theme, shared, setShared, closeOverlay, props } from "herdr";
import { neuronStatus, NEURON_LABELS } from "./neuron.js";

export default class NeuronStatusPreview extends View {
  render() {
    const palette = theme();
    return v_flex().size_full().p(20).gap(12).bg(palette.popover).text_color(palette.foreground)
      .child(div().font_semibold().text_size(15).child("神经信号 · 全部状态"))
      .children(Object.entries(NEURON_LABELS).map(([state, label]) => h_flex().h(42).gap(16).items_center()
        .child(neuronStatus(state, { size: 40 }))
        .child(div().w(100).text_size(13).child(label))
        .child(neuronStatus(state, { size: 24 }))
        .child(neuronStatus(state, { size: 18 }))))
      .child(h_flex().gap(18).text_size(12).items_center()
        .child(div().id("neuron-pause").cursor_pointer().text_color(palette.accent)
          .on_click(() => setShared("neuron.motionPaused", !shared("neuron.motionPaused")))
          .child(shared("neuron.motionPaused") ? "播放动效" : "暂停动效"))
        .child(div().id("neuron-close").cursor_pointer().text_color(palette.muted)
          .on_click(() => closeOverlay(props().overlay)).child("关闭")));
  }
}
