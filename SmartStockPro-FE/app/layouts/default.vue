<script setup>
</script>

<template>
  <div class="min-h-screen flex flex-col">
    <navbar/>
    <main class="flex-1 flex flex-col h-[90%]! mt-14">
      <slot />
    </main>
  </div>
</template>
