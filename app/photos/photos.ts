import type { StaticImageData } from 'next/image'
import firebirdOnTheBench from '@/public/images/photos/firebird-on-the-bench.webp'
import churchWindows from '@/public/images/photos/church-windows.webp'
import photo20261028 from '@/public/images/photos/photo-2026-10-28.webp'
import photo1 from '@/public/images/photos/photo-1.webp'
import photo20261106 from '@/public/images/photos/photo-2026-11-06.webp'
import photo202611062 from '@/public/images/photos/photo-2026-11-06-2.webp'
import photo202611063 from '@/public/images/photos/photo-2026-11-06-3.webp'
import photo20261104 from '@/public/images/photos/photo-2026-11-04.webp'
import photo20261204 from '@/public/images/photos/photo-2026-12-04.webp'
import photo20261206 from '@/public/images/photos/photo-2026-12-06.webp'
import photo20261113 from '@/public/images/photos/photo-2026-11-13.webp'
import photo202612042 from '@/public/images/photos/photo-2026-12-04-2.webp'
import photo20261029 from '@/public/images/photos/photo-2026-10-29.webp'

// The Photos page shows this list, in this order (newest first, by hand). Each image is a static
// import from public/images/photos/, so its width and height are known at build time and a missing
// file fails the build. Prepare a file with `node scripts/photo-prep.mjs <original>` first.

export type Photo = {
  image: StaticImageData
  /** What is in the picture, for people who cannot see it. Not shown. */
  alt: string
  camera: string
  lens?: string
  /** Exposure, as the camera reports it: '23mm · f/8 · 1/34 s · ISO 640' */
  settings?: string
  /** Film stock, for film. Digital photos leave it out. */
  film?: string
  location: string
  /** ISO date, shown as month and year */
  date?: string
}

export const photos: Photo[] = [
  {
    image: photo202612042,
    alt: 'Black and white photo of a twisting wooden sculpture made of fanned slats, casting hard shadows on a waterfront plaza. Three people walk past in the background, with a stone fortress wall and spire behind.',
    camera: 'Fujifilm X100VI',
    settings: '23mm · f/4 · 1/1000 s · ISO 500',
    location: 'Oslo, Norway',
    date: '2026-12-04',
  },
  {
    image: photo20261029,
    alt: 'Close-up of a young blonde child peering over the edge of a dark table, chin resting on small fingers curled over the edge. Warm amber light fills the dim, blurred room behind.',
    camera: 'Fujifilm X100VI',
    settings: '23mm · f/4 · 1/34 s · ISO 800',
    location: 'Haugesund, Norway',
    date: '2026-10-29',
  },
  {
    image: photo20261113,
    alt: 'A woman in a knit beanie, cream scarf and dark olive waxed coat stands at a street corner, hands in her pockets, gazing off to the side in warm, muted autumn light.',
    camera: 'Fujifilm X100VI',
    settings: '23mm · f/5.6 · 1/420 s · ISO 500',
    location: 'Gdansk, Poland',
    date: '2026-11-13',
  },
  {
    image: photo20261206,
    alt: 'A person in a black puffer jacket pulls its collar up over their head, hiding their face completely. Behind them, warm low sun lights a red brick wall and concrete steps.',
    camera: 'Fujifilm X100VI',
    settings: '23mm · f/4 · 1/500 s · ISO 640',
    location: 'Haugesund, Norway',
    date: '2026-12-06',
  },
  {
    image: photo20261204,
    alt: 'Black and white view of the Oslo Opera House, its sloping white roof and glass walls crowded with tiny figures, as strong sunbeams cut across the foreground in hazy light.',
    camera: 'Fujifilm X100VI',
    settings: '23mm · f/16 · 1/250 s · ISO 800',
    location: 'Oslo, Norway',
    date: '2026-12-04',
  },
  {
    image: photo20261104,
    alt: 'A whitewashed shed with a red clay-tile roof in low sun, leaf shadows across its wall, against a deep blue sky; a peeling yellow wall stands beside it.',
    camera: 'Fujifilm X100VI',
    settings: '23mm · f/8 · 1/500 s · ISO 400',
    location: 'Haugesund, Norway',
    date: '2026-11-04',
  },
  {
    image: photo202611063,
    alt: 'Golden hour photo of trees overhanging parking lot',
    camera: 'Fujifilm X100VI',
    settings: '23mm · f/4.5 · 1/250 s · ISO 200',
    location: 'Haugesund, Norway',
    date: '2026-11-06',
  },
  {
    image: photo202611062,
    alt: 'Black and white photo of fencing and grass',
    camera: 'Fujifilm X100VI',
    settings: '23mm · f/4.5 · 1/300 s · ISO 200',
    location: 'Haugesund, Norway',
    date: '2026-11-06',
  },
  {
    image: photo20261106,
    alt: 'Black and white photo of bus stop fogged with early morning condensation',
    camera: 'Fujifilm X100VI',
    settings: '23mm · f/5 · 1/340 s · ISO 200',
    location: 'Haugesund, Norway',
    date: '2026-11-06',
  },
  {
    image: photo1,
    alt: 'Close up photo of the bridge of a Fender Telecaster Custom Select',
    camera: 'Fujifilm X100VI',
    settings: '23mm · f/4 · 1/40 s · ISO 250',
    location: 'MusikkHuset Haugesund',
    date: '2026-10-30',
  },
  {
    image: photo20261028,
    alt: 'A wire fence on posts crosses rough yellow grass towards a grey sea breaking on a rocky shore under low cloud; a Norwegian flag flies from a tall pole beside a railed tarmac path on the right.',
    camera: 'Fujifilm X100VI',
    settings: '23mm · f/10 · 1/42 s · ISO 500',
    location: 'Haugesund, Norway',
    date: '2026-10-28',
  },
  {
    image: firebirdOnTheBench,
    alt: 'A red Gibson Firebird on a workbench mat, its white pickguard and chrome bridge catching the light from a window behind it.',
    camera: 'Fujifilm X100VI',
    settings: '23mm · f/8 · 1/34 s · ISO 640',
    location: 'MusikkHuset, Haugesund',
    date: '2026-10-30',
  },
  {
    image: churchWindows,
    alt: 'Three arched, leaded windows in a white wooden church wall, lit warm by a low sun under a pale blue sky.',
    camera: 'Fujifilm X100VI',
    settings: '23mm · f/16 · 1/52 s · ISO 500',
    location: 'Haugesund',
    date: '2026-10-29',
  },
]
