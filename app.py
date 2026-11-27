"""CustomTkinter GUI for GSF ID Extractor & Play Register Helper."""

from __future__ import annotations

import threading
import webbrowser
from tkinter import messagebox
from typing import Optional

import customtkinter as ctk

from adb_helper import (
    UNCERTIFIED_URL,
    DeviceInfo,
    clear_play_cache,
    extract_gsf_id,
    list_devices,
    reboot_device,
    resolve_adb_path,
)
from i18n import STRINGS

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class GsfIdApp(ctk.CTk):
    """Main application window for GSF ID extraction and Play registration."""

    def __init__(self) -> None:
        super().__init__()
        self.lang = "en"
        self.devices: list[DeviceInfo] = []
        self.current_gsf_id = ""
        self.current_hex_id = ""
        self.is_busy = False

        self.geometry("700x740")
        self.minsize(640, 660)
        self._build_ui()
        self._apply_language()
        self.after(200, self.refresh_devices)

    def _t(self, key: str) -> str:
        return STRINGS[self.lang][key]

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, padx=16, pady=(14, 6), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        self.title_label = ctk.CTkLabel(
            header,
            text="",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        )
        self.title_label.grid(row=0, column=0, sticky="w")

        self.lang_switch = ctk.CTkSegmentedButton(
            header,
            values=["EN", "မြန်မာ"],
            command=self._on_lang_change,
            width=120,
        )
        self.lang_switch.set("EN")
        self.lang_switch.grid(row=0, column=1, sticky="e")

        # Main Tabs
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=1, column=0, padx=16, pady=(0, 14), sticky="nsew")
        self.tab_tool_name = "Tool"
        self.tab_guide_name = "Guide"
        self.tabview.add(self.tab_tool_name)
        self.tabview.add(self.tab_guide_name)

        self._build_tool_tab(self.tabview.tab(self.tab_tool_name))
        self._build_guide_tab(self.tabview.tab(self.tab_guide_name))

    def _build_tool_tab(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(3, weight=1)

        # 1. Device Card
        dev_card = ctk.CTkFrame(parent)
        dev_card.grid(row=0, column=0, padx=8, pady=(6, 8), sticky="ew")
        dev_card.grid_columnconfigure(0, weight=1)

        self.dev_section_lbl = ctk.CTkLabel(
            dev_card, text="", font=ctk.CTkFont(size=13, weight="bold"), anchor="w"
        )
        self.dev_section_lbl.grid(row=0, column=0, columnspan=2, padx=12, pady=(10, 4), sticky="w")

        self.device_menu = ctk.CTkOptionMenu(
            dev_card, values=[""], command=self._on_device_selected
        )
        self.device_menu.grid(row=1, column=0, padx=(12, 8), pady=(0, 8), sticky="ew")

        self.refresh_btn = ctk.CTkButton(dev_card, text="", width=110, command=self.refresh_devices)
        self.refresh_btn.grid(row=1, column=1, padx=(0, 12), pady=(0, 8))

        self.device_meta_lbl = ctk.CTkLabel(
            dev_card, text="", font=ctk.CTkFont(size=12), text_color="#A0A8B0", anchor="w"
        )
        self.device_meta_lbl.grid(row=2, column=0, columnspan=2, padx=12, pady=(0, 10), sticky="w")

        # 2. Extraction Card
        ext_card = ctk.CTkFrame(parent)
        ext_card.grid(row=1, column=0, padx=8, pady=(0, 8), sticky="ew")
        ext_card.grid_columnconfigure(0, weight=1)

        self.ext_section_lbl = ctk.CTkLabel(
            ext_card, text="", font=ctk.CTkFont(size=13, weight="bold"), anchor="w"
        )
        self.ext_section_lbl.grid(row=0, column=0, columnspan=2, padx=12, pady=(10, 6), sticky="w")

        self.extract_btn = ctk.CTkButton(
            ext_card,
            text="",
            height=38,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.start_extraction,
        )
        self.extract_btn.grid(row=1, column=0, columnspan=2, padx=12, pady=(0, 8), sticky="ew")

        self.gsf_entry = ctk.CTkEntry(
            ext_card,
            height=38,
            font=ctk.CTkFont(family="Consolas", size=16, weight="bold"),
            justify="center",
        )
        self.gsf_entry.grid(row=2, column=0, columnspan=2, padx=12, pady=(0, 4), sticky="ew")
        self.gsf_entry.configure(state="readonly")

        self.hex_lbl = ctk.CTkLabel(
            ext_card, text="", font=ctk.CTkFont(size=11), text_color="#8C96A0", anchor="w"
        )
        self.hex_lbl.grid(row=3, column=0, columnspan=2, padx=12, pady=(0, 8), sticky="w")

        btn_row = ctk.CTkFrame(ext_card, fg_color="transparent")
        btn_row.grid(row=4, column=0, columnspan=2, padx=12, pady=(0, 10), sticky="ew")
        btn_row.grid_columnconfigure((0, 1), weight=1)

        self.copy_btn = ctk.CTkButton(
            btn_row, text="", fg_color="#2B7A4B", hover_color="#22613B", command=self.copy_gsf_id
        )
        self.copy_btn.grid(row=0, column=0, padx=(0, 6), sticky="ew")

        self.open_reg_btn = ctk.CTkButton(
            btn_row, text="", fg_color="#1F538D", hover_color="#173F6B", command=self.open_register_page
        )
        self.open_reg_btn.grid(row=0, column=1, padx=(6, 0), sticky="ew")

        # 3. Helper Actions Card
        hlp_card = ctk.CTkFrame(parent)
        hlp_card.grid(row=2, column=0, padx=8, pady=(0, 8), sticky="ew")
        hlp_card.grid_columnconfigure((0, 1), weight=1)

        self.hlp_section_lbl = ctk.CTkLabel(
            hlp_card, text="", font=ctk.CTkFont(size=13, weight="bold"), anchor="w"
        )
        self.hlp_section_lbl.grid(row=0, column=0, columnspan=2, padx=12, pady=(10, 6), sticky="w")

        self.clear_cache_btn = ctk.CTkButton(
            hlp_card, text="", fg_color="#555B66", hover_color="#41464F", command=self.on_clear_cache
        )
        self.clear_cache_btn.grid(row=1, column=0, padx=(12, 6), pady=(0, 10), sticky="ew")

        self.reboot_btn = ctk.CTkButton(
            hlp_card, text="", fg_color="#8B3A3A", hover_color="#6E2C2C", command=self.on_reboot
        )
        self.reboot_btn.grid(row=1, column=1, padx=(6, 12), pady=(0, 10), sticky="ew")

        # 4. Live Log Console
        log_card = ctk.CTkFrame(parent)
        log_card.grid(row=3, column=0, padx=8, pady=(0, 6), sticky="nsew")
        log_card.grid_columnconfigure(0, weight=1)
        log_card.grid_rowconfigure(1, weight=1)

        self.log_section_lbl = ctk.CTkLabel(
            log_card, text="", font=ctk.CTkFont(size=12, weight="bold"), anchor="w"
        )
        self.log_section_lbl.grid(row=0, column=0, padx=12, pady=(8, 2), sticky="w")

        self.log_box = ctk.CTkTextbox(log_card, font=ctk.CTkFont(family="Consolas", size=11), height=110)
        self.log_box.grid(row=1, column=0, padx=12, pady=(0, 10), sticky="nsew")
        self.log_box.configure(state="disabled")

    def _build_guide_tab(self, parent: ctk.CTkFrame) -> None:
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=1)

        self.guide_title_lbl = ctk.CTkLabel(
            parent, text="", font=ctk.CTkFont(size=15, weight="bold"), anchor="w"
        )
        self.guide_title_lbl.grid(row=0, column=0, padx=12, pady=(10, 6), sticky="w")

        self.guide_box = ctk.CTkTextbox(
            parent, font=ctk.CTkFont(size=13), wrap="word"
        )
        self.guide_box.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="nsew")

    def _on_lang_change(self, value: str) -> None:
        self.lang = "my" if value == "မြန်မာ" else "en"
        self._apply_language()

    def _apply_language(self) -> None:
        self.title(self._t("app_title"))
        self.title_label.configure(text=self._t("app_title"))
        self.dev_section_lbl.configure(text=self._t("device_section"))
        self.refresh_btn.configure(text=self._t("refresh"))
        self.ext_section_lbl.configure(text=self._t("extract_section"))
        self.extract_btn.configure(
            text=self._t("extracting") if self.is_busy else self._t("extract_btn")
        )
        self.copy_btn.configure(text=self._t("copy_btn"))
        self.open_reg_btn.configure(text=self._t("open_reg_btn"))
        self.hlp_section_lbl.configure(text=self._t("helpers_section"))
        self.clear_cache_btn.configure(text=self._t("clear_cache_btn"))
        self.reboot_btn.configure(text=self._t("reboot_btn"))
        self.log_section_lbl.configure(text=self._t("log_section"))
        self.guide_title_lbl.configure(text=self._t("guide_title"))

        self.guide_box.configure(state="normal")
        self.guide_box.delete("1.0", "end")
        self.guide_box.insert("1.0", self._t("guide_body"))
        self.guide_box.configure(state="disabled")

        self._update_device_labels()
        self._update_gsf_display()

    def _log(self, msg: str) -> None:
        def _append() -> None:
            self.log_box.configure(state="normal")
            self.log_box.insert("end", msg + "\n")
            self.log_box.see("end")
            self.log_box.configure(state="disabled")

        self.after(0, _append)

    def _selected_device(self) -> Optional[DeviceInfo]:
        if not self.devices:
            return None
        current_label = self.device_menu.get()
        for dev in self.devices:
            if dev.display_label == current_label:
                return dev
        return self.devices[0]

    def _update_device_labels(self) -> None:
        dev = self._selected_device()
        if not dev:
            self.device_menu.configure(values=[self._t("no_devices")])
            self.device_menu.set(self._t("no_devices"))
            self.device_meta_lbl.configure(text=f"{self._t('model')}: -   |   {self._t('android')}: -   |   {self._t('root_status')}: -")
            return

        if dev.state == "unauthorized":
            root_txt = self._t("unauthorized")
        elif dev.is_rooted:
            root_txt = f"{self._t('rooted')} ({dev.root_method})"
        else:
            root_txt = self._t("no_root")

        ver_txt = f"{dev.android_version} (API {dev.api_level})" if dev.android_version else "-"
        self.device_meta_lbl.configure(
            text=f"{self._t('model')}: {dev.model or '-'}   |   {self._t('android')}: {ver_txt}   |   {self._t('root_status')}: {root_txt}"
        )

    def _on_device_selected(self, _value: str) -> None:
        self._update_device_labels()

    def _update_gsf_display(self) -> None:
        self.gsf_entry.configure(state="normal")
        self.gsf_entry.delete(0, "end")
        if self.current_gsf_id:
            self.gsf_entry.insert(0, self.current_gsf_id)
            self.hex_lbl.configure(text=f"{self._t('hex_label')}: {self.current_hex_id}")
        else:
            self.gsf_entry.insert(0, self._t("gsf_placeholder"))
            self.hex_lbl.configure(text="")
        self.gsf_entry.configure(state="readonly")

    def refresh_devices(self) -> None:
        if not resolve_adb_path():
            self._log(self._t("adb_missing"))
            return

        def _worker() -> None:
            try:
                devs = list_devices()
            except Exception as exc:
                self._log(f"ADB Error: {exc}")
                devs = []

            def _apply() -> None:
                self.devices = devs
                if devs:
                    labels = [d.display_label for d in devs]
                    self.device_menu.configure(values=labels)
                    self.device_menu.set(labels[0])
                    self._log(f"Detected {len(devs)} device(s).")
                else:
                    self._log(self._t("no_devices"))
                self._update_device_labels()

            self.after(0, _apply)

        threading.Thread(target=_worker, daemon=True).start()

    def start_extraction(self) -> None:
        if self.is_busy:
            return
        dev = self._selected_device()
        if not dev:
            self._log(self._t("no_devices"))
            return

        self.is_busy = True
        self.extract_btn.configure(state="disabled", text=self._t("extracting"))

        def _worker() -> None:
            result = extract_gsf_id(dev, log_cb=self._log)

            def _done() -> None:
                self.is_busy = False
                self.extract_btn.configure(state="normal", text=self._t("extract_btn"))
                if result.success:
                    self.current_gsf_id = result.gsf_id
                    self.current_hex_id = result.hex_id
                    self._update_gsf_display()
                    self._log(f"SUCCESS via {result.method}: {result.gsf_id}")
                else:
                    err_map = {
                        "unauthorized": self._t("err_unauthorized"),
                        "no_root": self._t("err_no_root"),
                        "not_found": self._t("err_not_found"),
                    }
                    self._log(err_map.get(result.error_code, result.message))

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def copy_gsf_id(self) -> None:
        if not self.current_gsf_id:
            return
        self.clipboard_clear()
        self.clipboard_append(self.current_gsf_id)
        self.copy_btn.configure(text=self._t("copied"))
        self.after(1500, lambda: self.copy_btn.configure(text=self._t("copy_btn")))

    def open_register_page(self) -> None:
        webbrowser.open(UNCERTIFIED_URL)

    def on_clear_cache(self) -> None:
        dev = self._selected_device()
        if not dev or dev.state != "device":
            self._log(self._t("no_devices"))
            return
        if not messagebox.askyesno(self._t("confirm_title"), self._t("confirm_clear")):
            return
        ok, msg = clear_play_cache(dev)
        self._log(f"Clear Play Cache: {'OK' if ok else 'Failed'} ({msg})")

    def on_reboot(self) -> None:
        dev = self._selected_device()
        if not dev or dev.state != "device":
            self._log(self._t("no_devices"))
            return
        if not messagebox.askyesno(self._t("confirm_title"), self._t("confirm_reboot")):
            return
        ok, msg = reboot_device(dev)
        self._log(f"Reboot: {'Sent' if ok else msg}")


if __name__ == "__main__":
    app = GsfIdApp()
    app.mainloop()
