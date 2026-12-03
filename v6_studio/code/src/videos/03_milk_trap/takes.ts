import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';

export const PROPS: Props = {};
export const TAKES: Take[] = [
  {name: 'hook', why: 'mid-action Frame 0: pushing overflowing cart toward exit, push in on shock', keys: [
    K(R.hook, 'youngman', 'MS', 14, 4, 42, {push: 1.08}),
    K(R.hook + 2.6, 'youngman', 'MCU', -12, 3, 40, {move: 'arc', dur: 1.2, push: 1.07}),
  ]},
  {name: 'loop', why: 'outside sidewalk: walking in with no cart', keys: [
    K(R.loop, ['youngman', 'grandma'], 'FS', 24, 8, 44, {push: 1.05}),
    K(R.loop + 1.8, 'youngman', 'MS', 14, 4, 42, {move: 'arc', dur: 1.0, push: 1.05}),
  ]},
  {name: 'doors', why: 'stepping inside past store owner', keys: [
    K(R.doors, ['youngman', 'goldman'], 'MS', -18, 5, 44, {push: 1.06}),
  ]},
  {name: 'cart', why: 'oversized empty cart handed to him', keys: [
    K(R.cart, ['youngman', 'goldman'], 'FS', 26, 8, 46, {push: 1.05}),
    K(R.cart + 2.5, 'youngman', 'MCU', -16, 4, 40, {move: 'arc', dur: 1.1, push: 1.06}),
  ]},
  {name: 'empty', why: 'pushing empty cart down center aisle', keys: [
    K(R.empty, 'youngman', 'MS', 12, 5, 44, {push: 1.07}),
    K(R.empty + 2.0, 'youngman', 'MCU', -10, 3, 40, {move: 'arc', dur: 0.9, push: 1.06}),
  ]},
  {name: 'milk', why: 'milk hidden at the far back wall', keys: [
    K(R.milk, ['youngman', 'shopper2'], 'FS', 18, 6, 44, {push: 1.06}),
    K(R.milk + 1.9, 'youngman', 'MS', -14, 4, 40, {move: 'arc', dur: 0.9, push: 1.05}),
  ]},
  {name: 'aisle', why: 'walking back through bakery and displays', keys: [
    K(R.aisle, 'youngman', 'MS', 16, 8, 44, {push: 1.06}),
    K(R.aisle + 2.8, 'youngman', 'MCU', -16, 8, 42, {move: 'arc', dur: 1.1, push: 1.06}),
  ]},
  {name: 'shelf', why: 'ankle-level cheap cereal vs eye-level pricey box', keys: [
    K(R.shelf, 'youngman', 'MS', 24, 6, 44, {push: 1.05}),
    K(R.shelf + 3.2, 'youngman', 'MCU', 10, 2, 40, {move: 'arc', dur: 1.0, push: 1.06}),
    K(R.shelf + 6.4, 'preacher', 'MCU', -18, 3, 40, {move: 'arc', dur: 1.0, push: 1.05}),
  ]},
  {name: 'checkout', why: 'drained at checkout register with full cart', keys: [
    K(R.checkout, ['youngman', 'goldman'], 'FS', 28, 7, 44, {push: 1.05}),
    K(R.checkout + 3.0, 'youngman', 'MCU', 14, 4, 40, {move: 'arc', dur: 1.1, push: 1.06}),
  ]},
  {name: 'aha', why: 'outside finale: skip the cart takeaway', keys: [
    K(R.aha, ['youngman', 'goldman'], 'FS', 22, 8, 44, {push: 1.05}),
    K(R.aha + 4.5, 'youngman', 'MS', -14, 4, 42, {move: 'arc', dur: 1.2, push: 1.05}),
    K(R.aha + 9.5, 'youngman', 'MCU', 8, 2, 38, {move: 'arc', dur: 1.2, push: 1.07}),
  ]},
];
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];