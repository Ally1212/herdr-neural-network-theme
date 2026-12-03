import { View, div, svg } from "gpui-kit";
import { h_flex, v_flex, InputState, Input } from "gpui-base";
import { agents, spaces, run, theme, shared, setShared, props, openOverlay, closeOverlay, layout } from "herdr";

const SCOPE = "workspace.agentScope";
const PROJECT_ICONS = new Map([]);

function projectIcon(space, palette) {
  const [path, color] = PROJECT_ICONS.get(space?.name?.toLowerCase()) ?? ["mods/workspace-chrome/folder.svg", "muted"];
  return svg(path).size(16).flex_none().text_color(palette[color] ?? palette.accent);
}

function sidebarWidth(node) {
  if (node?.id === "sidebar") return node.size?.px ?? Infinity;
  return Math.min(Infinity, ...(node?.children ?? []).map(sidebarWidth));
}

export default class WorkspaceSwitcher extends View {
  init(_props, cx) {
    if (!props()?.picker) return;
    this.filter = "";
    const allScope = shared(SCOPE) !== "current";
    this.at = Math.max(0, this.rows().findIndex(row => allScope ? row.id === "all" : row.active));
    this.scroll = 0;
    this.handle = cx.focus_handle();
    this.input = InputState.new({ placeholder: "搜索工作区或机器…" });
    this.input.on("change", (_event, context) => {
      this.filter = this.input.value();
      this.at = 0;
      this.scroll = 0;
      context.notify();
    });
    this.input.on("submit", () => this.select(this.rows()[this.at]));
    this.input.focus();
    cx.timer.after(100, () => this.input.focus());
  }

  rows() {
    const query = this.filter.trim().toLowerCase();
    const list = agents();
    const rows = [{ id: "all", name: "全部工作区", count: list.length }];
    for (const space of spaces()) {
      rows.push({ ...space, count: list.filter(agent => agent.space === space.id).length });
    }
    return rows.filter(row => !query || `${row.name} ${row.machine ?? ""}`.toLowerCase().includes(query));
  }

  select(row) {
    if (!row) return;
    setShared(SCOPE, row.id === "all" ? "all" : "current");
    if (row.id !== "all") run("space.select", { id: row.id });
    closeOverlay(props().overlay);
  }

  popup(palette) {
    const rows = this.rows();
    this.at = Math.max(0, Math.min(this.at, rows.length - 1));
    const height = Math.min(288, Math.max(32, rows.length * 32));
    const maxScroll = Math.max(0, rows.length * 32 - height);
    this.scroll = Math.max(0, Math.min(this.scroll, maxScroll));
    if (this.at * 32 < this.scroll) this.scroll = this.at * 32;
    if ((this.at + 1) * 32 > this.scroll + height) this.scroll = (this.at + 1) * 32 - height;
    const allScope = shared(SCOPE) !== "current";
    return v_flex().id("workspace-picker").track_focus(this.handle).w_full().p(10).gap(8)
      .bg(palette.popover).text_size(13).text_color(palette.foreground)
      .on_key_down((event, context) => {
        if (event.key === "escape") closeOverlay(props().overlay);
        else if (rows.length && event.key === "down") this.at = (this.at + 1) % rows.length;
        else if (rows.length && event.key === "up") this.at = (this.at + rows.length - 1) % rows.length;
        else return;
        context.stop_propagation();
        context.notify();
      })
      .child(h_flex().h(34).flex_none().px(9).gap(7).items_center().rounded(6)
        .border_1().border_color(palette.accent)
        .child(svg("mods/workspace-chrome/search.svg").size(14).text_color(palette.muted))
        .child(Input.new(this.input).flex_1().h_full().text_size(13).text_color(palette.foreground)))
      .child(div().px(7).text_size(11).text_color(palette.muted).child("选择工作区 · 右键管理"))
      .child(v_flex().id("workspace-options").relative().h(height).flex_none().overflow_hidden()
        .on_scroll_wheel((event, context) => {
          this.scroll = Math.max(0, Math.min(this.scroll - event.delta.y, maxScroll));
          this.at = Math.max(Math.ceil(this.scroll / 32), Math.min(this.at, Math.floor((this.scroll + height) / 32) - 1));
          context.notify();
        })
        .when(!rows.length, element => element.child(div().px(8).py(7).text_color(palette.muted).child("没有匹配的工作区")))
        .children(rows.map((row, index) => {
          if ((index + 1) * 32 <= this.scroll || index * 32 >= this.scroll + height) return null;
          const selected = row.id === "all" ? allScope : !allScope && row.active;
          return h_flex().id(`workspace-option-${row.id}`).absolute().left(0).right(0)
            .top(index * 32 - this.scroll).h(32).px(8).gap(8).items_center().rounded(5)
            .when(row.id === "all" && rows.length > 1, element => element.border_b(1).border_color(palette.border))
            .when(index === this.at, element => element.bg(palette.selected))
            .hover(element => element.bg(palette.hover)).cursor_pointer()
            .tooltip([row.name, row.machine, row.folder].filter(Boolean).join(" · "))
            .on_click(() => this.select(row))
            .when(row.id !== "all", element => element.on_mouse_down("right", () => {
              closeOverlay(props().overlay);
              openOverlay({ mod: "menu", kind: "popup", width: 200, height: 260, props: { tab: "space", target: { id: row.id } } });
            }))
            .child(row.id === "all" ? svg("mods/workspace-chrome/layers.svg").size(16).text_color(palette.accent) : projectIcon(row, palette))
            .child(div().flex_1().min_w(0).truncate().when(selected, element => element.font_semibold()).child(row.name))
            .when(Boolean(row.machine), element => element.child(div().text_size(10).text_color(palette.muted).child(row.machine)))
            .child(div().w(22).text_right().text_size(11).text_color(palette.muted).child(String(row.count)))
            .child(div().w(12).text_color(palette.accent).when(selected, element => element.child(svg("mods/workspace-chrome/check.svg").size(12))));
        }).filter(Boolean)))
      .child(h_flex().h(28).px(7).items_center().justify_between().text_size(11).text_color(palette.muted)
        .child("↑ ↓ 选择 · Enter 切换 · Esc 关闭")
        .child(div().id("workspace-new").px(5).py(4).rounded(4).cursor_pointer().hover(element => element.bg(palette.hover).text_color(palette.foreground))
          .on_click(() => { setShared(SCOPE, "current"); closeOverlay(props().overlay); run("space.new"); }).child("新建工作区")));
  }

  render() {
    const palette = theme();
    if (props()?.picker) return this.popup(palette);
    const current = spaces().find(space => space.active);
    const list = agents();
    const allScope = shared(SCOPE) !== "current";
    const scoped = allScope ? list : list.filter(agent => agent.space === current?.id);
    const count = scoped.length;
    const blocked = scoped.filter(agent => agent.status === "blocked").length;
    const label = allScope ? "全部工作区" : current?.name ?? "选择工作区";
    const tooltip = `${label} · ${count} 个智能体${blocked ? ` · ${blocked} 个待处理` : ""}；点击切换范围，选择全部不切换当前终端`;
    const scopeIcon = () => allScope
      ? svg("mods/workspace-chrome/layers.svg").size(16).flex_none().text_color(palette.accent)
      : projectIcon(current, palette);
    const openPicker = () => openOverlay({ mod: "ziheng-current-workspaces", kind: "popup", width: 380, height: 0.7, props: { picker: true } });
    if (sidebarWidth(layout()) < 160) {
      return h_flex().size_full().px(6).items_center()
        .child(h_flex().id("workspace-scope").h(28).w_full().rounded(6).items_center().justify_center()
          .hover(element => element.bg(palette.hover)).cursor_pointer()
          .accessibility_label(`${label}，${count} 个智能体，切换工作区`).tooltip(tooltip)
          .on_click(openPicker).child(scopeIcon()));
    }
    return h_flex().id("workspace-top").size_full().px(8).gap(5).items_center().text_size(12).text_color(palette.foreground)
      .on_mouse_down("left", (_event, context) => context.stop_propagation())
      .child(h_flex().id("workspace-scope").h(28).flex_1().min_w(0).px(8).gap(7).items_center().rounded(6).cursor_pointer()
        .font_semibold().hover(element => element.bg(palette.hover))
        .accessibility_label(`${label}，${count} 个智能体，切换工作区`).tooltip(tooltip)
        .on_click(openPicker)
        .child(scopeIcon())
        .child(div().flex_1().min_w(0).truncate().child(label))
        .child(div().flex_none().text_size(11).text_color(palette.muted).child(String(count)))
        .child(svg("mods/workspace-chrome/chevron-down.svg").size(12).flex_none().text_color(palette.muted)));
  }
}
