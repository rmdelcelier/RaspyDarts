"""Headless Pygame tests. Hardware and application services are stand-ins."""

import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame as pg
import include
from include import ccarousel as carousel


def button(action, **attrs):
    return dict(id=action, action=action, **attrs)


class CarouselTest(unittest.TestCase):
    def setUp(self):
        pg.display.init()
        pg.font.init()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.menu = dict(layout="carousel", carousel_animation=False)
        self.items = [
            button("local_game"),
            button("network"),
            button("gallery"),
            button("back"),
            button("update"),
        ]
        config = NS(menu=lambda name: self.menu, keys=lambda key: [key], button_id=lambda b: b["id"])
        self.host = NS(
            screen=pg.display.set_mode((1024, 600)),
            menus=lambda: config,
            file_class=NS(theme_dir=folder.name),
            lang=NS(translate=str),
            styled_text=lambda b: b["text"],
            dmd=Mock(),
            rpi=Mock(),
            update_screen=Mock(),
            menu_exit=Mock(return_value=None),
            main_menu_drawn=Mock(),
            wait_event_time=50,
            volume_key=Mock(),
            wait_validation=Mock(return_value=False),
        )
        self.modules = patch.multiple(
            include,
            create=True,
            cvoice=NS(menu_command=lambda *a: None),
            cmenus=NS(key_name=str, as_list=lambda k: [k] if k else []),
        )
        self.modules.start()
        self.addCleanup(self.modules.stop)

    def choose(self, *keys, initial=None, hook=None):
        self.host.rpi.listen_inputs.side_effect = keys
        return carousel.run(
            self.host, "main", self.items, self.items + [button("infos", shortcut="F9")], hook, initial
        )

    def test_opt_in_only(self):
        for config in (
            {},
            {"layout": "grid"},
            {"layout": "carousel", "carousel_orientation": "bad"},
            {"carousel_orientation": "vertical"},
        ):
            self.assertIsNone(carousel.orientation(config))
        self.assertEqual(carousel.orientation(self.menu), "horizontal")
        self.assertEqual(
            carousel.orientation(dict(neon_carrousel=True, carousel_orientation="vertical")), "vertical"
        )

    def test_horizontal_wrap_and_remember(self):
        self.assertIs(self.choose("left", "validate"), self.items[2])
        self.assertIs(self.choose("validate"), self.items[2])
        self.assertIs(self.choose("right", "validate"), self.items[0])

    def test_vertical_resize_and_initial(self):
        self.menu["carousel_orientation"] = "vertical"
        self.assertIs(self.choose("down", "resize", "validate", initial="network"), self.items[2])
        self.assertIs(self.choose("down", "validate"), self.items[0])

    def test_footer_and_return(self):
        self.assertIs(self.choose("down", "right", "validate"), self.items[4])
        self.menu["carousel_orientation"] = "vertical"
        self.assertIs(self.choose("left", "right", "validate"), self.items[4])
        self.assertIs(self.choose("up", "right", "up", "validate"), self.items[2])

    def test_encoder(self):
        self.assertIs(self.choose("previous", "validate"), self.items[-1])
        self.assertIs(self.choose("previous", "next", "validate"), self.items[0])

    def test_shortcut_back_and_volume(self):
        self.assertEqual(self.choose("volume", "F9")["action"], "infos")
        self.host.volume_key.assert_called_once_with("volume")
        self.assertIs(self.choose("back"), self.items[3])

    def test_disabled_and_cancelled(self):
        self.items[0]["unavailable"] = True
        self.items[1]["confirm"] = "check"
        self.assertIs(self.choose("validate", "right", "validate", "right", "validate"), self.items[2])
        self.host.wait_validation.assert_called_once_with("check")

    def test_hook_and_network(self):
        self.assertEqual(self.choose(hook=lambda: button("restart"))["action"], "restart")
        self.host.menu_exit.return_value = button("netresume")
        self.assertEqual(self.choose()["action"], "netresume")

    def test_touch_and_geometry(self):
        for vertical in [True, False]:
            for size in [(800, 600), (1024, 600), (1920, 1080)]:
                self.host.screen = pg.display.set_mode(size)
                view = carousel.View(
                    self.host, "main", self.menu, *carousel.split(self.items, vertical), vertical
                )
                view.draw()
                center = view.zones["card", 0]
                self.assertEqual(center.centerx, size[0] // 2)
                self.assertEqual(center.w > center.h, vertical)
                other = view.zones["card", 1]
                self.assertFalse(other.colliderect(center))
                self.assertIsNone(view.click(other.center, lambda: None))
                view.draw()
                self.assertIs(view.click(center.center, lambda: None), self.items[1])
                self.assertIs(view.click(view.zones["bar", 0].center, lambda: None), self.items[3])

    def test_single_and_empty(self):
        self.items = self.items[:1]
        self.assertIs(self.choose("right", "down", "validate"), self.items[0])
        self.items = [button("back")]
        self.assertIsNone(self.choose())

    def test_corrupt_or_external_image(self):
        (self.root / "bad.png").write_text("not a picture")
        self.assertIsNone(carousel.asset(self.root, "bad.png"))
        self.assertIsNone(carousel.asset(self.root, "../no.png"))
        self.items[0]["background"] = {"image": "bad.png"}
        self.assertIs(self.choose("validate"), self.items[0])

    def test_legacy_modes(self):
        self.menu.update(neon_carrousel=True, carousel_orientation="vertical")
        self.items.insert(1, button("menu:miscellaneous"))
        self.assertEqual(self.choose("right", "right", "validate")["action"], "menu:miscellaneous")
        self.menu["carousel_orientation"] = "horizontal"
        self.assertEqual(self.choose("right", "validate")["action"], "menu:miscellaneous")

    def test_selected_asset_and_missing_hover(self):
        thumb = pg.Surface((40, 10))
        thumb.fill((255, 0, 0))
        pg.image.save(thumb, str(self.root / "normal.png"))
        b = self.items[0]
        b.update(background={"image": "normal.png"}, selected={"background": {"image": "missing.png"}})
        view = carousel.View(self.host, "main", self.menu, self.items, [], True)
        self.assertNotEqual(view.tile(b, True).get_at((0, 0)), view.tile(b, False).get_at((0, 0)))

    def test_voice_and_disabled_memory(self):
        self.menu["remember"] = False
        self.assertIs(self.choose("right", "validate"), self.items[1])
        self.assertIs(self.choose("validate"), self.items[0])
        with patch.object(include.cvoice, "menu_command", return_value=self.items[2]):
            self.assertIs(self.choose(), self.items[2])

    def test_real_animation(self):
        self.menu["carousel_animation"] = True
        self.assertIs(self.choose("right", "validate"), self.items[1])
        self.assertGreater(self.host.update_screen.call_count, 2)


if __name__ == "__main__":
    unittest.main()
