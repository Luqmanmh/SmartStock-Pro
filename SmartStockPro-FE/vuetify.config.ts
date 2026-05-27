import { defineVuetifyConfiguration } from 'vuetify-nuxt-module/custom-configuration'

export default defineVuetifyConfiguration({
  icons: {
    defaultSet: 'mdi',
  },
  theme: {
    defaultTheme: 'light',
    themes: {
      light: {
        colors: {
          primary: '#76ABAE',
          secondary: '#303841',
          tertiary : '#FF5722',
          neutral: '#F5F5F5'
        }
      }
    }
  }
})