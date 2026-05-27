<script setup>
import debounce from 'lodash.debounce';
const api = useApi()
const isloading = ref(true)

const category_list = ref([])
const query = ref('')
const category_picks = ref([])
const emit = defineEmits(['querys'])

const fetchCategoryList = async () => {
  let error = false
  try {
    isloading.value = true
    category_list.value = await api('category/list', {
      method: 'GET'
    })
  } catch (err) {
    console.log('error getting items', err)
    error = true
    reloadNuxtApp()
  } finally {
    if (!error) {
      isloading.value = false
    }
  }
}



const handleBounce = debounce(() => {
  defQuerys()
}, 500)

const defQuerys = () => {
  emit('querys', {
    query:query.value,
    category_picks:category_picks.value
  })
}

onMounted(async () => {
  await Promise.all([
    fetchCategoryList(),
  ])
})


</script>

<template>
  <v-row class="">
    <v-col cols="6">
      <div>
        <v-text-field label="Search item or SKU" type="text" autocomplete="false" v-model="query" variant="outlined"
          density="comfortable" hide-details clearable @update:model-value="handleBounce"/>
      </div>
    </v-col>
    <v-col cols="4">
      <div>
        <v-autocomplete clearable chips label="Category" :items="category_list" multiple v-model="category_picks"
           item-title="category_name" item-value="id" density="comfortable" hide-details autocomplete="false"
           @update:model-value="handleBounce"
          variant="outlined"></v-autocomplete>
      </div>
    </v-col>
    <v-col cols="2" class="align-content-center">
      <div class=" w-fit mx-auto">
        <v-btn
        color="tertiary"
        size="large"
        class="px-6 mx-auto"
        @click="defQuerys()"
        >
        <v-icon>mdi mdi-magnify</v-icon>
        Search</v-btn>
      </div>
    </v-col>
  </v-row>
</template>