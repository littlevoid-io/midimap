import spec from '../../spec/palette.json'

// The colors the panel offers for a binding or a group (`rrggbb`): the palette of the host, which gives every new
// binding and group one of them, then white.
export const SWATCHES = [...spec.palette, 'ffffff']
