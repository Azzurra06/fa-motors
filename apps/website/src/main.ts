import './styles/main.css';
import { initDefilement } from './modules/defilement';
import { initEntete } from './modules/entete';
import { initExploration } from './modules/exploration';
import { initMecanique, initMessages, initParcoursOnglets, initTarifs } from './modules/interactions';
import { initScenes } from './modules/scenes';
import { initZone } from './modules/zone';
import { initLumieres } from './scenes/relight';

// Un module en panne ne doit jamais bloquer les autres.
for (const init of [
  initLumieres,
  initEntete,
  initDefilement,
  initExploration,
  initParcoursOnglets,
  initMecanique,
  initTarifs,
  initZone,
  initMessages,
  initScenes,
]) {
  try {
    init();
  } catch (e) {
    console.error(e);
  }
}
