import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';

export const PROPS: Props = {};
export const TAKES: Take[] = [
  {name: 'hook', why: 'Frame 0 MID-ACTION: actor pushing full cart side-profile in lobby -> 5f whip to winking Goldman', keys: [
    K(R.hook, 'youngman', 'WS', 8, 7, 50, {settle: [0.08, 0.3], sx: -0.14, push: 1.08}),
    K(R.hook + 2.3, 'goldman', 'MCU', 10, 4, 40, {move: 'whip', dur: 0.18, push: 1.07}),
  ]},
  {name: 'laugh', why: 'doubters mock in wide lobby -> punch in on deflated Goldman', keys: [
    K(R.laugh, 'man', 'MS', 12, 5, 42, {settle: [0.06, 0.3], push: 1.06}),
    K(R.laugh + 2.2, 'woman', 'MS', -12, 5, 42, {move: 'arc', dur: 0.45, push: 1.06}),
    K(R.laugh + 4.3, 'goldman', 'MCU', 6, 4, 40, {move: 'arc', dur: 0.55, push: 1.07}),
  ]},
  {name: 'limit', why: 'tired shopper walks straight down open aisle', keys: [
    K(R.limit, 'shopper', 'MS', 6, 6, 44, {settle: [0.06, 0.3], push: 1.07}),
    K(R.limit + 3.0, 'shopper', 'MCU', -6, 4, 40, {move: 'arc', dur: 0.7, push: 1.07}),
  ]},
  {name: 'idea', why: 'high-angle cutaway -> punch-in on Goldman eureka in open lobby', keys: [
    K(R.idea, 'goldman', 'FS', 12, 20, 44, {settle: [0.06, 0.3], push: 1.08}),
    K(R.idea + 2.6, 'goldman', 'MCU', 6, 4, 38, {move: 'dolly', dur: 0.6, push: 1.08}),
  ]},
  {name: 'reject', why: 'row of 3 untouched carts + glaring shoppers in open lobby (3 keys <=2.5s)', keys: [
    K(R.reject, ['shopper2', 'preacher'], 'FS', 8, 10, 48, {settle: [0.05, 0.3], push: 1.05}),
    K(R.reject + 2.4, 'goldman', 'MS', -8, 6, 42, {move: 'arc', dur: 0.6, push: 1.06}),
    K(R.reject + 4.9, 'goldman', 'MCU', 8, 4, 40, {move: 'arc', dur: 0.6, push: 1.06}),
  ]},
  {name: 'actors', why: 'Goldman winks -> 5f whip to clean side-profile hired actor pushing full cart in lobby', keys: [
    K(R.actors, 'goldman', 'MCU', 12, 4, 40, {settle: [0.06, 0.3], push: 1.06}),
    K(R.actors + 2.3, 'youngman', 'WS', 6, 7, 50, {move: 'whip', dur: 0.18, sx: -0.14, push: 1.08}),
  ]},
  {name: 'greeter', why: 'sunny exterior storefront: smiling greeter hands cart to real customer', keys: [
    K(R.greeter, ['youngwoman', 'shopper2'], 'FS', 10, 7, 46, {settle: [0.06, 0.3], push: 1.06}),
    K(R.greeter + 2.8, 'shopper2', 'MCU', -12, 4, 40, {move: 'arc', dur: 0.65, push: 1.07}),
  ]},
  {name: 'flip', why: 'former doubters light up in open center aisle', keys: [
    K(R.flip, ['man', 'grandma'], 'FS', 6, 7, 46, {settle: [0.06, 0.3], push: 1.06}),
    K(R.flip + 2.6, 'man', 'MCU', 6, 4, 40, {move: 'arc', dur: 0.6, push: 1.07}),
  ]},
  {name: 'boom', why: '3X receipts celebration in open lobby', keys: [
    K(R.boom, ['goldman', 'man'], 'FS', 10, 8, 46, {settle: [0.08, 0.3], push: 1.06}),
    K(R.boom + 2.8, 'goldman', 'MCU', 6, 4, 40, {move: 'arc', dur: 0.65, push: 1.08}),
  ]},
  {name: 'aha', why: 'dynamic lobby walk-off: 3 keys <=2.5s as full cart glides behind Goldman', keys: [
    K(R.aha, 'goldman', 'FS', 14, 7, 46, {settle: [0.06, 0.3], push: 1.06}),
    K(R.aha + 2.5, 'goldman', 'MS', 8, 5, 42, {move: 'arc', dur: 0.7, push: 1.06}),
    K(R.aha + 5.0, 'goldman', 'MCU', 6, 3, 38, {move: 'arc', dur: 0.7, push: 1.07}),
  ]},
];
export const KICKS: Kick[] = [];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];