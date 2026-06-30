<template>
  <nav>
    <!--<RouterLink to="/">Go to Home</RouterLink>
    <RouterLink to="/about">Go to About</RouterLink> works but below looks better-->
    <div>
      <a href="/">Home</a> |
      <a href="/preview">Preview</a> |
      <a href="/upload">Upload</a> |
      <a href="/testy">Arr matey</a> |
      <a href="/render">Render it</a> |
      <a href="/non-existent-path">Broken Link</a>
    </div>
  </nav>

  <Toast />

  <Divider />
  <main class="min-h-screen w-full bg-[#F0F0E8] justify-center items-start py-12 px-4 md:px-8"> <!--class="min-h-screen flex flex-col" -->
    <router-view />
  </main>
  <DynamicDialog/><!--prolly here? yup and same below methink..yup single Toast component can be here too -->
  <ConfirmDialog/>
  
</template>

<script>
  import { defineComponent } from 'vue'
  import './index.css';

  export default defineComponent({
    name: 'App',
    /*setup() {
      console.log("euuh App gon",window.location)
      const currentPath = ref(window.location.hash) //no hash..oh prolly have to use createWebHashHistory when invoking createRouter smh..
      window.addEventListener('hashchange', () => {
        console.log("euuh App gon change..from",currentPath.value, window.location.hash); 
        currentPath.value = window.location.hash
      })
    }*/
  })
</script>
