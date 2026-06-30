
//import PlannerLayout from '../layouts/PlannerLayout.vue'
//import docRender from '@/pages/docRender.vue'
//import aDocDownload from '@/components/workflow/aDocDownload.vue'

const routes = [
    { //..loaded-on demand below for faster loading than above import
      path: '/', component:  () => import('../layouts/MainLayout.vue'),
      children: [
        { path: '', component: () => import('../pages/landingPage.vue') },
        { path: 'preview', component: () => import('../pages/cleanerPreview.vue') }, //otherPreview.vue'
        { path: 'upload', component: () => import('../pages/newUploadPg.vue') },
        { path: 'testy', component: ()=> import('../pages/testPage.vue') },
        //{ path: 'step', component: ()=> import('../pages/stepperPage.vue') },
        { path: 'render', component: () => import('../pages/renderDocument.vue') },
        //{ path: '/documents/:id', name: 'documents', component: () => import('@/pages/docRender.vue'), props: true }, //umm need to use name? >>yup along with those slashes it seems
        { path: '/docDownload/:id', name: 'docDownload', component: () => import('@/components/workflow/aDocDownload.vue'), props: true },
      ]
    },
    // Always leave this as last one,
    // but you can also remove it
    {
      path: '/:catchAll(.*)*',
      component: () => import('../pages/ErrorNotFound.vue')
    }
  ]
  
  export default routes
  