import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
//import vue from '@vitejs/plugin-vue'
import vueJsx from '@vitejs/plugin-vue-jsx'
import vueDevTools from 'vite-plugin-vue-devtools'
import tailwindcss from '@tailwindcss/vite'
import Components from 'unplugin-vue-components/vite'; //umm just in Dev tho?!?
import {PrimeVueResolver} from '@primevue/auto-import-resolver';
import VueMacros from 'vue-macros/vite'; //vue-macros/vite';
import Inspect from 'vite-plugin-inspect';
import Vue from "@vitejs/plugin-vue";

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    //vue(),
    Components({
      resolvers: [
        PrimeVueResolver() //allow to just use primevue components without need to import them
      ]
    }),
    VueMacros({
      plugins: {
        vue: Vue(), //umm double import would solve borking? >>nope! that's what was the issue and (tho weird bork on first run  then it run....weird)
      },
    }),
    /*vue({ //bof nope...>> above simple form better
      template: {
        compilerOptions: {
          // Treat 'splitbutton' as a custom element
          isCustomElement: (tag) => tag === 'SplitButton' || tag === 'Button'
          // Or use a regex/pattern: tag => tag.includes('-')
        }
      }
    }),*/
    vueJsx(),
    vueDevTools(),
    tailwindcss(),
    Inspect(),//nope too many errors or was it cause of the double vue() above? >>huh maybe? as run properly after single Vue() import.
    // ..it works...no ideas hot to use tho >> oh some inspection with link shown after npm run dev >> http://localhost:4200/__inspect/
  ],
  optimizeDeps:{},
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)) //HA!
    },
  },
  envPrefix:"VITA_", //smh does read from .env file!
  server:{
    host: true, // Exposes to 0.0.0.0 
    port: 4200, // frontend port
    proxy: {
      '/api': {
        target: 'http://localhost:8000', // backend address
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ''),
      } // all trafic to “http://localhost:4200/api/…” will be proxified to “http://localhost:8000/api/…”.
    },
    /*cors: {//umm just this perhaps? using just 'true' very baad!! prolly wasnt issue 'twas python .env superseding wha
      origin:'http://localhost:4200', // Must match the Vite dev server URL exactly"
      methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
      //allowedHeaders: ['Content-Type', 'Authorization']
    }*/
  }
})
