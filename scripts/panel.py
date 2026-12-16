"""ROS 2 flight deck for Santa Express. The motion mapping is independent of Tk."""
import os
import subprocess
import time
import tkinter as tk
from pathlib import Path

import rclpy
from geometry_msgs.msg import Twist, Vector3
from std_msgs.msg import Bool


def velocity(keys):
    """A positive angular Z turns the nose to the pilot's left."""
    message = Twist()
    message.linear.x = 4.6 * (('w' in keys) - ('s' in keys))
    message.linear.z = 5.0 * (('up' in keys) - ('down' in keys))
    message.angular.z = 1.2 * (('a' in keys) - ('d' in keys))
    return message


def main():
    rclpy.init()
    node = rclpy.create_node('express_pilot')
    driver = node.create_publisher(Twist, '/santa/cmd_vel', 10)
    commands = {key: node.create_publisher(Bool, '/santa/' + key, 10)
                for key in ('home', 'tour', 'gift')}

    def send(key, value=True):
        commands[key].publish(Bool(data=value))

    root = tk.Tk()
    root.title('Santa Express  /  Flight deck')
    bg, panel, light, gold = '#0e2530', '#1d3a48', '#f2f9f7', '#ffdb90'
    root.configure(bg=bg, padx=16, pady=14)
    root.attributes('-topmost', True)
    root.resizable(False, False)
    root.geometry('+18+54')
    now = time.monotonic
    pressed, held, releases, controls = set(), set(), {}, {}
    last_seen = last_gift = 0
    pending = touring = following = False
    count = 0
    status = tk.StringVar(value='Connecting to Gazebo')
    info = tk.StringVar(value='Hold a direction and release to hover')
    meter = tk.StringVar(value='— m')
    tally = tk.StringVar(value='00')

    def label(parent, row, col, text, size, color, span=1, anchor='w'):
        args = {'textvariable': text} if isinstance(text, tk.Variable) else {'text': text}
        tk.Label(parent, **args, bg=bg, fg=color, font=('Sans', size, 'bold'),
                 anchor=anchor).grid(row=row, column=col, columnspan=span,
                                     sticky='ew', padx=3, pady=2)

    label(root, 0, 0, 'SANTA  EXPRESS', 15, light, 2)
    label(root, 0, 2, 'ROS 2', 9, gold, anchor='e')
    label(root, 1, 0, status, 9, '#83e5cc', 3)
    tk.Frame(root, height=1, bg=panel).grid(row=2, column=0, columnspan=3, sticky='ew', pady=9)
    label(root, 3, 0, 'ALTITUDE', 8, '#a3c3ca', 2)
    label(root, 3, 2, 'GIFTS', 8, '#a3c3ca', anchor='e')
    label(root, 4, 0, meter, 18, light, 2)
    label(root, 4, 2, tally, 18, gold, anchor='e')
    label(root, 12, 0, info, 9, '#c4dadc', 3, 'center')

    def telemetry(p):
        nonlocal last_seen
        last_seen = now()
        meter.set(f'{p.z:.1f} m')
        state = 'Tour' if touring else ('Flying' if pressed else 'Manual')
        status.set(f'●  {state}      X {p.x:+.1f} m      Y {p.y:+.1f} m')

    def bells():
        try:
            subprocess.Popen(['paplay', str(Path(__file__).absolute().parent / 'audio/bells.wav')])
        except FileNotFoundError:
            root.bell()

    def receipt(message):
        nonlocal pending, count
        pending = False
        if message.data:
            count += 1
            tally.set(f'{count:02d}')
            info.set('Gift released   ·   Ready for another flight')
            print('Gift created', count, flush=True)
            bells()
        else:
            info.set('Gazebo could not create the gift')

    node.create_subscription(Vector3, '/santa/position', telemetry, 10)
    node.create_subscription(Bool, '/santa/receipt', receipt, 10)

    def brake():
        nonlocal touring
        pressed.clear()
        touring = False
        send('tour', False)
        driver.publish(Twist())
        info.set('Hover   ·   Hold a direction to fly')

    def home():
        brake()
        send('home')
        info.set('Returning to the square')

    def tour():
        nonlocal touring
        if touring:
            return brake()
        pressed.clear()
        touring = True
        send('tour')
        info.set('Village tour   ·   H to return')

    def camera(mode):
        nonlocal following
        following = mode
        data = 'track_mode: NONE'
        if mode:
            data = ('track_mode: FOLLOW follow_target: {name: "Santa"} '
                    'follow_offset: {x:-5.7 y:-5.4 z:1.65} follow_pgain: 0.15 track_pgain: 0.15')
        subprocess.Popen(['gz', 'topic', '-t', '/gui/track', '-m', 'gz.msgs.CameraTrack', '-p', data])
        cam.configure(text='F   Free view' if mode else 'F   Follow')

    def gift():
        nonlocal last_gift, pending
        if pending or now()-last_gift < 2.7 or now()-last_seen > 1.5:
            return
        pending = True
        last_gift = now()
        send('gift')
        info.set('Santa is waving…')

    def button(row, col, text, fn=None, color=panel, span=1):
        b = tk.Button(root, text=text, command=fn, relief='flat', font=('Sans', 10, 'bold'),
                      bg=color, fg=light, activebackground='#147360', activeforeground='white',
                      cursor='hand2', disabledforeground='#f9c8d1', takefocus=False,
                      width=11*span, pady=10)
        b.grid(row=row, column=col, columnspan=span, sticky='ew', padx=2, pady=3)
        return b

    def down(key):
        nonlocal touring
        if key in controls:
            if touring:
                send('tour', False)
                touring = False
            pressed.add(key)

    for key, text, row, col in [('a', 'A   Turn left', 5, 0), ('w', 'W   Forward', 5, 1),
                                ('d', 'D   Turn right', 5, 2), ('up', '↑   Climb', 6, 0),
                                ('s', 'S   Back', 6, 1), ('down', '↓   Descend', 6, 2)]:
        b = controls[key] = button(row, col, text)
        b.bind('<ButtonPress-1>', lambda e, k=key: down(k))
        b.bind('<ButtonRelease-1>', lambda e, k=key: pressed.discard(k))
    button(7, 0, 'X   Hover', brake, '#126457')
    button(7, 1, 'H   Home', home, '#126457')
    button(7, 2, 'T   Tour', tour, '#126457')
    cam = button(8, 0, 'F   Follow', lambda: camera(not following))
    button(8, 1, 'B   Play bells', bells, span=2)
    give = button(9, 0, 'SPACE     Wave and give a gift', gift, '#bc3047', 3)
    actions = {'space': gift, 't': tour, 'x': brake, 'f': lambda: camera(not following),
               'h': home, 'b': bells}

    def onkey(event):
        k = event.keysym.lower()
        if k in releases:
            root.after_cancel(releases.pop(k))
        if k in held:
            return
        held.add(k)
        if k in actions:
            actions[k]()
        else:
            down(k)

    def keyup(event):
        k = event.keysym.lower()
        def done():
            held.discard(k)
            pressed.discard(k)
            releases.pop(k, None)
        releases[k] = root.after(25, done)

    root.bind('<KeyPress>', onkey)
    root.bind('<KeyRelease>', keyup)
    root.bind('<FocusOut>', lambda e: (pressed.clear(), held.clear()))

    def tick():
        nonlocal pending
        for _ in range(5):
            rclpy.spin_once(node, timeout_sec=0)
        online = now()-last_seen < 1.5 and commands['gift'].get_subscription_count() > 0
        if not online:
            status.set('Waiting for Gazebo')
        if pending and now()-last_gift > 9:
            pending = False
            info.set('No release confirmation')
        give.configure(state='normal' if online and not pending and now()-last_gift > 2.7 else 'disabled')
        for k, widget in controls.items():
            widget.configure(bg='#168b75' if k in pressed else panel)
        driver.publish(velocity(pressed))
        root.after(42, tick)

    tick()
    root.after(4500, lambda: camera(True) if not following else None)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            driver.publish(Twist())
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
