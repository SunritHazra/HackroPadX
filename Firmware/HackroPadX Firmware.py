import board
from kmk.kmk_keyboard import KMKKeyboard
from kmk.scanners import DiodeConfiguration
from kmk.keys import KC
from kmk.modules.encoder import EncoderHandler
from kmk.modules.layers import Layers
from kmk.extensions.media_keys import MediaKeys
from kmk.extensions.oled import OLED, OLED_DisplayMode, DisplayText

keyboard = KMKKeyboard()

keyboard.col_pins = (board.D6, board.D7, board.D8)
keyboard.row_pins = (board.D0, board.D1, board.D2)
keyboard.diode_orientation = DiodeConfiguration.COL2ROW

encoder_handler = EncoderHandler()
keyboard.modules.append(encoder_handler)
encoder_handler.pins = ((board.D9, board.D10, board.D3),)

oled = OLED(
    oled_addr=0x3C,
    to_display=DisplayText(
        entries=[
            DisplayText.Entry(text="HackroPadX", x=0, y=0),
            DisplayText.Entry(text="Layer: 0", x=0, y=16),
        ]
    ),
    i2c=None,
    scl=board.D4,
    sda=board.D5,
    width=128,
    height=64,
    flip=False,
)
keyboard.extensions.append(oled)

keyboard.extensions.append(MediaKeys())

layers = Layers()
keyboard.modules.append(layers)

keyboard.keymap = [
    [
        KC.VOLU, KC.MUTE, KC.VOLD,
        KC.MPRV, KC.PLAY, KC.MNXT,
        KC.COPY, KC.PASTE, KC.CUT,
    ],
]

encoder_handler.map = [
    ((KC.VOLU, KC.VOLD, KC.MUTE),),
]

if __name__ == '__main__':
    keyboard.go()
