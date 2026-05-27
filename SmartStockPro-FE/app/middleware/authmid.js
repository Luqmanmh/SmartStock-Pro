import { useAuthStore } from "@/stores/auth";

export default defineNuxtRouteMiddleware((to, from) => {
  const authStore = useAuthStore();

  if (!authStore.token) {
    return navigateTo("/login?message='not logged in'");
  }

  const allowedRoles = to.meta.role;
  const userRole = authStore.role ? authStore.role.toLowerCase() : "";

  if (allowedRoles && !allowedRoles.map((r) => r.toLowerCase()).includes(userRole)) {
    if (userRole === "admin") {
      return navigateTo("/admin?message=not_authorized");
    }

    if (userRole === "viewer") {
      return navigateTo("/view?message=not_authorized");
    }

    if (userRole === "staff" || userRole === "manager") {
      if (authStore.warehouseid) {
        return navigateTo(
          `/warehouse/${authStore.warehouseid}?message=not_authorized`,
        );
      } else {
        return navigateTo(`/warehouse/?message=not_authorized`);
      }
    }

    return navigateTo("/login?message=not_authorized");
  }
});
