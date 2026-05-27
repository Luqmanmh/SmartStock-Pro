<script setup>
definePageMeta({
  middleware: 'authmid',
  role: ['staff', 'manager']
})

const api = useApi()
const isloading = ref(true)
const page = ref(1)
const page_len = ref(20)
const item_list = ref([])
const warehouse_list = ref([])
const transferDialog = ref([])

const fetchItemList = async () => {
  let error = false
  try {
    isloading.value = true
    item_list.value = await api('transaction/list', {
      method: 'GET', query: {
        page_len: page_len.value,
        page: page.value
      }
    })
    transferDialog.value = Object.fromEntries(
      item_list.value?.data?.map(element => [element.id, false])
    )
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
const fetchWarehouseList = async () => {
  let error = false
  try {
    isloading.value = true
    warehouse_list.value = await api('warehouse/list', {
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

onMounted(async () => {
  await Promise.all([
    fetchItemList(),
    fetchWarehouseList(),
  ])

})
</script>

<template>
  <div class="p-10 flex flex-col gap-8" id="main-container">
    <div class="flex flex-col md:flex-row justify-between gap-5">
      <div>
        <h1 class="text-3xl font-semibold">Transfer List</h1>
        <p class=" text-gray-600">Manage incoming and outgoing interwarehouse transfer</p>
      </div>
    </div>
    <div v-for="(value, index) in item_list.data">
      <v-expansion-panels>
        <v-expansion-panel
          text="Lorem ipsum dolor sit amet consectetur adipisicing elit. Commodi, ratione debitis quis est labore voluptatibus! Eaque cupiditate minima">

          <template v-slot:title>
            <div class="flex justify-between w-3/4">
              <div class="flex items-center gap-2 w-1/3">
                <div class="gap-2 flex flex-col">
                  <v-icon v-if="!value.completion_status" color="tertiary" size="xxx-large">mdi
                    mdi-truck-fast-outline</v-icon>
                  <v-icon v-else color="primary" size="xxx-large">mdi mdi-package</v-icon>
                </div>
                <div class="gap-2 flex flex-col">
                  <p>Transfer Date</p>
                  <p>{{ new Date(value.transaction_date).toLocaleString() }}</p>
                </div>
              </div>
              <div class="gap-2 flex flex-col w-1/3">
                <p>Status</p>
                <div>
                  <v-chip v-if="!value.completion_status" color="tertiary" text-color="white" size="small"
                    variant="outlined" class="font-weight-bold text-uppercase">
                    In Transit
                  </v-chip>
                  <v-chip v-else color="primary" class="font-weight-bold text-uppercase" size="small"
                    variant="outlined">
                    Arrived
                  </v-chip>
                </div>
              </div>
              <div class="gap-2 flex flex-col w-1/3">
                <p>Route</p>
                <div class="flex items-center gap-2">
                  <span>
                    {{warehouse_list.find(item => item.id === value?.source_warehouse).warehouse_name}}
                  </span>
                  <v-icon>mdi mdi-arrow-right-thin</v-icon>
                  <span>
                    {{warehouse_list.find(item => item.id === value?.destination_warehouse).warehouse_name}}
                  </span>
                </div>
              </div>
            </div>

          </template>

          <template v-slot:text>
            <p>Item:</p>
            <div v-for="item in value.detail_list">
              <p>{{ item.product?.sku }}</p>
            </div>

          </template>
        </v-expansion-panel>
      </v-expansion-panels>
    </div>
  </div>

</template>