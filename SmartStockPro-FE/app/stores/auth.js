// stores/auth.js
import { defineStore } from "pinia";
export const useAuthStore = defineStore("auth", {
  state: () => ({
    token: null,
    refresh: null,
    role: null,
    username: null,
    userid: null,
    warehouseid: null,
    error: ref(null),
  }),
  // persist: true,
  persist: {
    storage: piniaPluginPersistedstate.cookies(),
  },
  actions: {
    async login(username, password) {
      const config = useRuntimeConfig();
      try {
        const response = await $fetch(
          `${config.public.apiBaseUrl}usermng/login`,
          {
            method: "POST",
            body: { username, password },
          },
        );
        this.token = response.access;
        this.refresh = response.refresh;
        this.role = response.role;
        this.userid = response.userid;
        this.username = response.username;
        this.warehouseid = response.warehouseid;
        this.error = null;
        return true;
      } catch (error) {
        this.error = "Login failed";
        return false;
      }
    },
    async signupPatient(username, email, password, repassword) {
      const config = useRuntimeConfig();
      try {
        const response = await $fetch(
          `${config.public.apiBaseUrl}usermng/signup`,
          { method: "POST", body: { username, email, password, repassword } },
        );
        return "success";
      } catch (error) {
        this.error = error.data.err || error.data.username;
        console.log(this.error);
        return this.error;
      }
    },

    logout() {
      this.token = null;
      this.refresh = null;
      this.role = null;
      this.userid = null;
      this.username = null;
      this.warehouseid = null;

      const authCookie = useCookie("auth");
      authCookie.value = null;
    },
  },
});
