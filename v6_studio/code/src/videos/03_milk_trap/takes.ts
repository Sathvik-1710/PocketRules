import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';

export const PROPS: Props = {};
export const TAKES: Take[] = [
  {name: 'hook', why: 'mid-action Frame 0: 3/4 side profile pushing overflowing cart across open lobby', keys: [
    K(R.hook, 'youngman', 'MS', 48, 6, 44, {push: 1.08}),
    K(R.hook + 2.6, 'youngman', 'MCU', 24, 4, 40, {move: 'arc', dur: 1.2, push: 1.07}),
  ]},
  {name: 'loop', why: 'outside sidewalk: walking in with no cart', keys: [
    K(R.loop, ['youngman', 'grandma'], 'FS', 24, 8, 44, {push: 1.05}),
    K(R.loop + 1.8, 'youngman', 'MS', 14, 4, 42, {move: 'arc', dur: 1.0, push: 1.05}),
  ]},
  {name: 'doors', why: 'stepping inside through center doorway', keys: [
    K(R.doors, ['youngman', 'goldman'], 'MS', 4, 5, 42, {push: 1.06}),
  ]},
  {name: 'cart', why: 'inside lobby: monster cart revealed clearly inside doorway/lobby', keys: [
    K(R.cart, ['youngman', 'goldman'], 'MS', 4, 8, 50, {push: 1.05}),
    K(R.cart + 2.5, 'youngman', 'MS', 32, 5, 42, {move: 'arc', dur: 1.1, push: 1.06}),
  ]},
  {name: 'empty', why: 'ahead in center aisle looking back at empty cart + worried face', keys: [
    K(R.empty, 'youngman', 'MS', 175, 6, 42, {push: 1.07}),
    K(R.empty + 2.0, 'youngman', 'MCU', -174, 4, 40, {move: 'arc', dur: 0.9, push: 1.06}),
  ]},
  {name: 'milk', why: 'open back corridor shot along x (clear of center shelves)', keys: [
    K(R.milk, ['youngman', 'shopper2'], 'FS', 92, 6, 44, {push: 1.06}),
    K(R.milk + 1.9, 'youngman', 'MS', 100, 4, 42, {move: 'arc', dur: 0.9, push: 1.05}),
  ]},
  {name: 'aisle', why: 'center aisle push toward camera with clean angle inside shelves', keys: [
    K(R.aisle, 'youngman', 'MS', 8, 8, 42, {push: 1.06}),
    K(R.aisle + 2.8, 'youngman', 'MCU', -6, 6, 40, {move: 'arc', dur: 1.1, push: 1.06}),
  ]},
  {name: 'shelf', why: 'ankle-level cheap cereal vs eye-level pricey box (strictly inside 2.1m aisle)', keys: [
    K(R.shelf, ['youngman', 'preacher'], 'FS', 4, 6, 44, {push: 1.05}),
    K(R.shelf + 3.2, 'youngman', 'MCU', 5, 2, 40, {move: 'arc', dur: 1.0, push: 1.06}),
    K(R.shelf + 6.4, 'preacher', 'MCU', -5, 3, 40, {move: 'arc', dur: 1.0, push: 1.05}),
  ]},
  {name: 'checkout', why: 'inside lobby looking west across counter + full cart (no storefront wall)', keys: [
    K(R.checkout, ['youngman', 'goldman'], 'FS', 112, 8, 46, {push: 1.05}),
    K(R.checkout + 3.0, 'youngman', 'MCU', 92, 4, 40, {move: 'arc', dur: 1.1, push: 1.06}),
  ]},
  {name: 'aha', why: 'outside finale: keep full cast cleanly inside frame', keys: [
    K(R.aha, ['youngman', 'goldman'], 'WS', 20, 8, 48, {push: 1.05}),
    K(R.aha + 4.5, ['youngman', 'goldman'], 'FS', -12, 5, 44, {move: 'arc', dur: 1.2, push: 1.05}),
    K(R.aha + 9.5, 'youngman', 'MCU', 6, 2, 38, {move: 'arc', dur: 1.2, push: 1.07}),
  ]},
];
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
