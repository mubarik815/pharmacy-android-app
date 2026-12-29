import os
import sqlite3

from kivy.app import App
from kivy.core.window import Window
from kivy.factory import Factory
from kivy.lang import Builder
from kivy.metrics import dp

KV = '''
#:import C kivy.utils.get_color_from_hex

<Btn@Button>:
    bg: '#1B7F5A'
    background_normal: ''
    background_down: ''
    background_color: C(self.bg) if self.state == 'normal' else C('#0F4D36')
    size_hint_y: None
    height: dp(48)
    bold: True

<Field@TextInput>:
    multiline: False
    write_tab: False
    size_hint_y: None
    height: dp(48)
    padding: dp(12), dp(13)

<Row@BoxLayout>:
    pid: 0
    title: ''
    info: ''
    low: False
    size_hint_y: None
    height: dp(72)
    padding: dp(10)
    spacing: dp(8)
    canvas.before:
        Color:
            rgba: C('#FFF1D6') if self.low else C('#FFFFFF')
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(10)]
    BoxLayout:
        orientation: 'vertical'
        Label:
            text: root.title
            color: C('#17231E')
            bold: True
            text_size: self.size
            shorten: True
            valign: 'middle'
        Label:
            text: root.info
            color: C('#55645D')
            text_size: self.size
            valign: 'middle'
    Btn:
        text: 'Sell 1'
        size_hint_x: None
        width: dp(76)
        on_release: app.sell(root.pid)
    Btn:
        text: 'Delete'
        bg: '#B3403A'
        size_hint_x: None
        width: dp(76)
        on_release: app.delete(root.pid, self)

BoxLayout:
    orientation: 'vertical'
    padding: dp(12)
    spacing: dp(8)
    canvas.before:
        Color:
            rgba: C('#EAF1ED')
        Rectangle:
            pos: self.pos
            size: self.size
    Label:
        text: 'Mini Market'
        color: C('#1B7F5A')
        font_size: '26sp'
        bold: True
        size_hint_y: None
        height: dp(40)
    Field:
        id: name
        hint_text: 'Product name'
    BoxLayout:
        size_hint_y: None
        height: dp(48)
        spacing: dp(8)
        Field:
            id: price
            hint_text: 'Price (ETB)'
            input_filter: 'float'
        Field:
            id: qty
            hint_text: 'Quantity'
            input_filter: 'int'
    Btn:
        text: 'Add product'
        on_release: app.add()
    Field:
        id: search
        hint_text: 'Search products'
        on_text: app.refresh()
    Label:
        id: status
        color: C('#17231E')
        size_hint_y: None
        height: dp(28)
    ScrollView:
        GridLayout:
            id: items
            cols: 1
            spacing: dp(8)
            size_hint_y: None
            height: self.minimum_height
'''


class MiniMarketApp(App):
    def build(self):
        Window.softinput_mode = 'below_target'
        # user_data_dir is writable on both Android and desktop
        self.db = sqlite3.connect(os.path.join(self.user_data_dir, 'market.db'))
        self.db.execute('CREATE TABLE IF NOT EXISTS products('
                        'id INTEGER PRIMARY KEY, name TEXT, price REAL, qty INTEGER)')
        self.pending_delete = None
        return Builder.load_string(KV)

    def on_start(self):
        self.refresh()

    def on_pause(self):
        return True

    def say(self, message):
        self.root.ids.status.text = message

    def add(self):
        ids = self.root.ids
        name = ids.name.text.strip()
        try:
            price, qty = float(ids.price.text), int(ids.qty.text)
        except ValueError:
            price, qty = -1, -1
        if not name or price < 0 or qty < 0:
            self.say('Enter a name, price and quantity')
            return
        with self.db:
            self.db.execute('INSERT INTO products(name, price, qty) VALUES(?,?,?)',
                            (name, price, qty))
        ids.name.text = ids.price.text = ids.qty.text = ''
        self.refresh()
        self.say(f'Added {name}')

    def sell(self, pid):
        with self.db:
            done = self.db.execute(
                'UPDATE products SET qty = qty - 1 WHERE id=? AND qty > 0', (pid,)).rowcount
        self.refresh()
        self.say('Sold 1' if done else 'Out of stock')

    def delete(self, pid, button):
        # First tap asks, second tap deletes
        if self.pending_delete != pid:
            self.pending_delete = pid
            button.text = 'Sure?'
            return
        with self.db:
            self.db.execute('DELETE FROM products WHERE id=?', (pid,))
        self.pending_delete = None
        self.refresh()
        self.say('Deleted')

    def refresh(self):
        items = self.root.ids.items
        items.clear_widgets()
        word = self.root.ids.search.text.strip()
        rows = self.db.execute(
            'SELECT id, name, price, qty FROM products WHERE name LIKE ? ORDER BY name',
            (f'%{word}%',)).fetchall()
        for pid, name, price, qty in rows:
            items.add_widget(Factory.Row(
                pid=pid, title=name, low=qty <= 5,
                info=f'{price:,.2f} ETB   |   {qty} in stock'))
        total = sum(r[2] * r[3] for r in rows)
        self.say(f'{len(rows)} products, stock value {total:,.2f} ETB' if rows
                 else 'No products to show. Add one above.')


if __name__ == '__main__':
    MiniMarketApp().run()
