import { useAuthStore } from '~/stores/auth';
export const useApi = () => {
  const authStore = useAuthStore();
  const config = useRuntimeConfig()
  const baseURL = config.public.apiBaseUrl;

  const api = $fetch.create({
    baseURL,
    onRequest({ request, options }) {
      if (authStore.token) {
        options.headers = {
          ...options.headers,
          Authorization: `Bearer ${authStore.token}`
        };
      }
    },
    async onResponseError({ request, response, options }) {
      if (response.status === 401) {      
        try {
          const refreshResponse = await $fetch(`${baseURL}usermng/refresh`, {
            method: 'POST',
            body: { refresh: authStore.refresh }
          });

          const newAccessToken = refreshResponse.access;
          authStore.token = newAccessToken; 

          options.headers.Authorization = `Bearer ${newAccessToken}`;
          return $fetch(request, options);

        } catch (e) {
          console.error("Failed to refresh token:", e); 
          authStore.logout();
          return Promise.reject(e);
        }
      }
    }
  });

  return api;
};