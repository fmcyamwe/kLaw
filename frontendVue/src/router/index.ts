import { createRouter, createWebHistory } from 'vue-router' //,createWebHashHistory 
import routes from './routes'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL), // test using createWebHashHistory()>>bof append hash# to every route which fucks 'em up 
  routes: routes,
})

export default router
