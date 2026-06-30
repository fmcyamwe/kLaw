import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'
//import './index.css' //for tailwind...toReview--prolly not here
import PrimeVue from 'primevue/config';
import DialogService from 'primevue/dialogservice';
import ToastService from 'primevue/toastservice'; //for using toast smh
import ConfirmationService from 'primevue/confirmationservice';
import Noir from './lib/themes/Noir.js';

//umm serieux for below? > yup or it doesnt show smh even isCustomElement in vite.config.ts doesnt show smh
//import SplitButton from 'primevue/splitbutton';
//import InputText from 'primevue/inputtext';
//import Button from 'primevue/button';

const app = createApp(App)

app.use(createPinia())
app.use(router)
app.use(PrimeVue, {// to use tailwind have to add > , { unstyled: true } ...though seems default anyway?
    theme: { //huh looks way better..toReview > https://primevue.org/theming/styled
        preset: Noir,
        options: {
            prefix: 'p',
            darkModeSelector: '.p-dark',
            cssLayer: false,
        }
    }
})
app.use(ToastService) //sheesh
app.use(DialogService)
app.use(ConfirmationService);

//app.component('InputText', InputText);
//app.component('Button', Button);
//app.component('SplitButton', SplitButton);

app.mount('#app')
