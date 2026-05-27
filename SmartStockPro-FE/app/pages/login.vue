<script setup>
import { useAuthStore } from '@/stores/auth';
const router = useRouter()
const authStore = useAuthStore()
const unamemail = ref('')
const pass = ref('')
const isLoading = ref(false)

const handleLogin = async () => {
  remError()
  isLoading.value = true
  const log = await authStore.login(unamemail.value, pass.value)
  isLoading.value = false
  if (log) {
    if (authStore.role.toLowerCase() == 'admin') {
      return router.push('/admin')
    } else {
      if (authStore.warehouseid) {
        return navigateTo(
          `/warehouse/inventory/${authStore.warehouseid}?message=not_authorized`,
        );
      } else {
        return navigateTo(`/warehouse/?message=not_authorized`);
      }
    }
  }
}

const remError = () => {
  authStore.error = null
}

</script>

<template>
  <div class=" h-full w-full flex flex-col justify-center">
    <div class="mx-auto w-1/3 border border-b-slate-300 justify-center">
      <div class="flex items-center gap-2 text-foreground-light bg-c-secondary w-full justify-center text-white p-4">
        <img src="/logo.png" alt="SmartStock Pro" width="43px" />
        <div>
          <p class=" text-xl">SmartStock Pro</p>
          <p class=" text-xs">PT Maju Bersama Digital</p>
        </div>
      </div>
      <div class="text-center pt-4">
        <p class="text-xl">Login ke dalam warehouse</p>
      </div>
      <div class="flex flex-col px-4 py-8">
        <v-form class="ga-8 d-flex flex-col">
          <v-text-field v-model="unamemail" variant="outlined" density="comfortable" label="Username or Email"
            hide-details type="username"></v-text-field>
          <v-text-field v-model="pass" variant="outlined" density="comfortable" label="Password" hide-details
            type="password"></v-text-field>
          <p v-if="authStore.error" class="text-red">{{ authStore.error }}</p>
          <v-btn color="primary" class="text-white" @click.prevent="handleLogin()" @keydown.enter="handleLogin()"
            type="submit">Login</v-btn>
        </v-form>
      </div>
    </div>
  </div>
</template>