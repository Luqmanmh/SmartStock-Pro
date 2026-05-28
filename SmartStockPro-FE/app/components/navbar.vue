<script setup>
import { useAuthStore } from '~/stores/auth';
const useAuth = useAuthStore()
const route = useRoute()

const handleLogout = async () => {
  useAuth.logout()
  await navigateTo('/login', { replace: true })
}

</script>

<template>
  <header>
    <nav
      class="flex items-center justify-between px-6 py-2 border-b border-b-slate-300 fixed top-0 bg-white! text-black w-full z-10">
      <div class="flex align-middle items-center gap-20">
        <div>
          <nuxt-link to="/" class="flex items-center gap-2 text-foreground-light no-underline">
            <v-img src="/logo.png" alt="SmartStock Pro" width="33px" />
            <p class="text-xl font-bold">SmartStock Pro</p>
          </nuxt-link>
        </div>

        <div v-if="useAuth.role?.toLowerCase() === 'staff' | useAuth.role?.toLowerCase() === 'manager'" class="flex gap-2">
          <nuxt-link :to="`/warehouse/inventory/${useAuth.warehouseid}`" class="p-1 rounded rounded-2"
            :class="route.path.includes('inventory') ? 'bg-c-tertiary text-white border border-c-tertiary' : 'bg-white hover:border hover:border-c-tertiary hover:text-c-tertiary'">Inventory</nuxt-link>
          <nuxt-link :to="`/warehouse/transfer/${useAuth.warehouseid}`" class="p-1 rounded rounded-2"
            :class="route.path.includes('transfer') ? 'bg-c-tertiary text-white border border-c-tertiary' : 'bg-white hover:border hover:border-c-tertiary hover:text-c-tertiary!'">Transfer</nuxt-link>
        </div>
      </div>

      <div v-if="!useAuth.token">
        <nuxt-link to="/login" class="no-underline font-medium text-slate-700 hover:text-blue-600">Login</nuxt-link>
      </div>

      <div v-if="useAuth.token" class="flex items-center gap-1">
        <div class="flex items-center gap-1 text-lg my-auto font-medium text-slate-700">
          <p class="mb-0 mr-1">{{ useAuth.username }}</p>
          <v-icon color="slate-600">mdi-account-circle</v-icon>
        </div>

        <v-tooltip text="Logout" location="bottom">
          <template v-slot:activator="{ props }">
            <v-btn v-bind="props" variant="text" icon="mdi-logout" color="tertiary" density="comfortable"
              @click.prevent="handleLogout()" />
          </template>
        </v-tooltip>
      </div>
    </nav>
  </header>
</template>