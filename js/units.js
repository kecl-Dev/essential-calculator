// Unit definitions. Each factor converts the unit to the category's base unit
// and is written as an exact decimal or fraction (international definitions).
import { Q } from './exact.js';

export const CATEGORIES = [
  {
    id: 'length', name: 'Length', units: [
      ['mm', 'Millimetre', '0.001'], ['cm', 'Centimetre', '0.01'], ['m', 'Metre', '1'],
      ['km', 'Kilometre', '1000'], ['in', 'Inch', '0.0254'], ['ft', 'Foot', '0.3048'],
      ['yd', 'Yard', '0.9144'], ['mi', 'Mile', '1609.344'], ['nmi', 'Nautical mile', '1852'],
    ],
  },
  {
    id: 'weight', name: 'Weight', units: [
      ['g', 'Gram', '0.001'], ['kg', 'Kilogram', '1'], ['t', 'Tonne', '1000'],
      ['oz', 'Ounce', '0.028349523125'], ['lb', 'Pound', '0.45359237'], ['st', 'Stone', '6.35029318'],
      ['jin', 'Jin (China)', '0.5'], ['catty', 'Catty (Hong Kong)', '0.60478982'],   // HK: Cap. 68
    ],
  },
  {
    id: 'temp', name: 'Temperature', units: [
      ['°C', 'Celsius'], ['°F', 'Fahrenheit'], ['K', 'Kelvin'],
    ],
  },
  {
    id: 'volume', name: 'Volume', units: [
      ['ml', 'Millilitre', '0.001'], ['L', 'Litre', '1'],
      ['tsp', 'Teaspoon (US)', '0.00492892159375'], ['tbsp', 'Tablespoon (US)', '0.01478676478125'],
      ['fl oz', 'Fluid ounce (US)', '0.0295735295625'], ['cup', 'Cup (US)', '0.2365882365'],
      ['pt', 'Pint (US)', '0.473176473'], ['qt', 'Quart (US)', '0.946352946'],
      ['gal', 'Gallon (US)', '3.785411784'], ['gal UK', 'Gallon (UK)', '4.54609'],
    ],
  },
  {
    id: 'area', name: 'Area', units: [
      ['cm²', 'Square centimetre', '0.0001'], ['m²', 'Square metre', '1'],
      ['ft²', 'Square foot', '0.09290304'], ['yd²', 'Square yard', '0.83612736'],
      ['tsubo', 'Tsubo (Japan)', '400/121'],
      ['ac', 'Acre', '4046.8564224'], ['ha', 'Hectare', '10000'], ['km²', 'Square kilometre', '1000000'],
    ],
  },
  {
    id: 'speed', name: 'Speed', units: [
      ['km/h', 'Kilometres per hour', '5/18'], ['mph', 'Miles per hour', '0.44704'],
      ['m/s', 'Metres per second', '1'], ['kn', 'Knot', '463/900'],
    ],
  },
];

// Temperature goes through Celsius; everything else through the base unit.
const toC = { '°C': (v) => v, '°F': (v) => v.sub(32).mul('5/9'), 'K': (v) => v.sub('273.15') };
const fromC = { '°C': (v) => v, '°F': (v) => v.mul('9/5').add(32), 'K': (v) => v.add('273.15') };

export function convert(cat, value, fromId, toId) {
  const v = Q.from(value);
  if (cat.id === 'temp') return fromC[toId](toC[fromId](v));
  const f = (id) => Q.from(cat.units.find((u) => u[0] === id)[2]);
  return v.mul(f(fromId)).div(f(toId));
}
