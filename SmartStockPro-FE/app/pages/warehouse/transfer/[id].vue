<script setup>
useHead({
  title: 'Manage Warehouse Transfers'
})
definePageMeta({
  middleware: 'authmid',
  role: ['staff', 'manager', 'admin']
})

import { useAuthStore } from '~/stores/auth';
const useAuth = useAuthStore()
const route = useRoute()
const api = useApi()
const isloading = ref(true)
const page_in = ref(1)
const page_out = ref(1)
const page_done = ref(1)
const page_len = ref(10)
const tab = ref('in')
const transferDialog = ref([])

const item_list = ref([])
const warehouse_list = ref([])
const incoming = ref([])
const outgoing = ref([])
const done = ref([])

const header_detail = [
  { title: "SKU ID", key: "product.sku", align: "start" },
  { title: "Product Name", key: "product.product_name", align: "start" },
  { title: "Category", key: "product.category_name", align: "start" },
  { title: "Count", key: "count", align: "end" },
  { title: "Unit Value", key: "singular_price", align: "end" },
]

const fetchItemList = async () => {
  let error = false
  try {
    isloading.value = true
    let response = await api('transaction/list', {
      method: 'GET', query: {
        page_len: page_len.value,
        incoming_page: page_in.value,
        outgoing_page: page_out.value,
        completed_page: page_done.value,
      }
    })

    item_list.value = { ...response.pagin_in, ...response.pagin_out, ...response.pagin_done }
    done.value = response?.done
    incoming.value = response?.in
    outgoing.value = response?.out
    transferDialog.value = Object.fromEntries(
      incoming.value?.map(element => [element.id, false])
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
const confirmArrival = async(id) => {
  try {
    const res = await api('transaction/create', {
      method: 'PUT',
      query: {
        tr_id : id
      }
    })
  } catch (err) {
    alert(err.response._data.error || 'Gagal menyimpan transaksi')
    console.log(err.response._data.error)
  } finally{
    transferDialog.value[id] = false
    fetchItemList()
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
  <!-- {{ incoming }} -->
  <div class="p-10 flex flex-col gap-8" id="main-container">
    <div v-if="useAuth.role?.toLowerCase() === 'admin'" class="flex gap-2">
      <nuxt-link :to="`/warehouse/inventory/${useAuth.warehouseid}`" class="p-1.5 rounded rounded-2"
        :class="route.path.includes('inventory') ? 'bg-c-tertiary text-white' : 'bg-white hover:border hover:border-c-tertiary hover:text-c-tertiary'">Inventory</nuxt-link>
      <nuxt-link :to="`/warehouse/transfer/${useAuth.warehouseid}`" class="p-1.5 rounded rounded-2"
        :class="route.path.includes('transfer') ? 'bg-c-tertiary text-white' : 'bg-white hover:border hover:border-c-tertiary hover:text-c-tertiary!'">Transfer</nuxt-link>
    </div>
    <div class="flex flex-col md:flex-row justify-between gap-5">
      <div>
        <h1 class="text-3xl font-semibold">Transfer List</h1>
        <p class=" text-gray-600">Manage incoming and outgoing interwarehouse transfer</p>
      </div>
    </div>
    <div>
      <v-tabs v-model="tab">
        <v-tab value="in">Incoming Transfers</v-tab>
        <v-tab value="out">Outgoing Transfers</v-tab>
        <v-tab value="done">Completed Transfers</v-tab>
      </v-tabs>

      <v-tabs-window v-model="tab">
        <v-tabs-window-item value="in" class="d-flex flex-column ga-2">
          <div v-for="(value, index) in incoming">
            <v-expansion-panels class="border">
              <v-expansion-panel>
                <template v-slot:title>
                  <div class="flex justify-between w-3/4">
                    <div class="flex items-center gap-2 w-1/4">
                      <div class="gap-2 flex flex-col">
                        <v-icon v-if="!value.completion_status" color="tertiary" size="xxx-large">mdi
                          mdi-truck-fast-outline</v-icon>
                        <v-icon v-else color="primary" size="xxx-large">mdi mdi-package</v-icon>
                      </div>
                      <div class="gap-2 flex flex-col">
                        <p>Transfer Number</p>
                        <p class=" uppercase">{{ value.transaction_number }}</p>
                      </div>
                    </div>
                    <div class="gap-2 flex flex-col w-1/4 justify-center">
                      <p>Transfer Date</p>
                      <p>{{ new Date(value.transaction_date).toLocaleString() }}</p>
                    </div>
                    <div class="gap-2 flex flex-col w-1/4 justify-center">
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
                    <div class="gap-2 flex flex-col w-1/4 justify-center">
                      <p>Route</p>
                      <div class="flex items-center gap-2 justify-between">
                        <div class="w-fit">
                          <p>
                            {{warehouse_list.find(item => item.id === value?.source_warehouse).warehouse_name}}
                          </p>
                        </div>
                        <v-icon>mdi mdi-arrow-right-thin</v-icon>
                        <p>
                          {{warehouse_list.find(item => item.id === value?.destination_warehouse).warehouse_name}}
                        </p>
                      </div>
                    </div>
                  </div>
                </template>
                <template v-slot:text>
                  <p class="text-c-secondary">ITEMIZED LIST</p>
                  <v-data-table :headers="header_detail" :items="value?.detail_list" hide-default-footer>
                    <template #item.singular_price="{ item }">
                      {{ Number(item.singular_price)?.toLocaleString('id-ID', {
                        style: 'currency', currency: 'IDR',
                        trailingZeroDisplay: 'stripIfInteger'
                      }) }}
                    </template>
                  </v-data-table>
                  <div class="flex justify-end">
                    <v-btn color="primary" @click="transferDialog[value.id] = !transferDialog[value.id]">Confirm
                      Arrival</v-btn>
                    <v-dialog v-model="transferDialog[value.id]">
                      <div>
                        <v-card class="mx-auto" width="30rem">
                          <template v-slot:title>
                            <span class="">Confirm Transfer Arrival</span>
                          </template>
                          <v-card-text class="bg-natural pt-4 d-flex flex-column ga-8">
                            <p class="text-center text-lg font">Confirm arrival of transfer number </p>
                            <p class="text-center text-lg font uppercase">{{ value?.transaction_number }}</p>
                          <div class="flex gap-2 justify-end">
                            <v-btn @click="transferDialog[value.id] = !transferDialog[value.id]">Cancel</v-btn>
                            <v-btn color="primary" @click.prevent="confirmArrival(value.id)">Confirm</v-btn>
                          </div>
                        </v-card-text>
                        </v-card>
                      </div>
                    </v-dialog>
                  </div>
                </template>
              </v-expansion-panel>
            </v-expansion-panels>
          </div>
          <div v-if="Object.keys(incoming).length === 0" class="flex justify-center py-4">
            <p>No incoming transfers</p>
          </div>
          <v-pagination :length="item_list.pagin_in?.total_pages" active-color="tertiary" v-model="page_in"
            :total-visible="5" @update:model-value="fetchItemList()">
          </v-pagination>
        </v-tabs-window-item>
        <v-tabs-window-item value="out" class="d-flex flex-column ga-2">
          <div v-for="(value, index) in outgoing">
            <v-expansion-panels class="border">
              <v-expansion-panel>
                <template v-slot:title>
                  <div class="flex justify-between w-3/4">
                    <div class="flex items-center gap-2 w-1/4">
                      <div class="gap-2 flex flex-col">
                        <v-icon v-if="!value.completion_status" color="tertiary" size="xxx-large">mdi
                          mdi-truck-fast-outline</v-icon>
                        <v-icon v-else color="primary" size="xxx-large">mdi mdi-package</v-icon>
                      </div>
                      <div class="gap-2 flex flex-col">
                        <p>Transfer Number</p>
                        <p class=" uppercase">{{ value.transaction_number }}</p>
                      </div>
                    </div>
                    <div class="gap-2 flex flex-col w-1/4 justify-center">
                      <p>Transfer Date</p>
                      <p>{{ new Date(value.transaction_date).toLocaleString() }}</p>
                    </div>
                    <div class="gap-2 flex flex-col w-1/4 justify-center">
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
                    <div class="gap-2 flex flex-col w-1/4 justify-center">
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
                  <p class="text-c-secondary">ITEMIZED LIST</p>
                  <v-data-table :headers="header_detail" :items="value?.detail_list" hide-default-footer>
                    <template #item.singular_price="{ item }">
                      {{ Number(item.singular_price)?.toLocaleString('id-ID', {
                        style: 'currency', currency: 'IDR',
                        trailingZeroDisplay: 'stripIfInteger'
                      }) }}
                    </template>
                  </v-data-table>
                </template>
              </v-expansion-panel>
            </v-expansion-panels>
          </div>
          <div v-if="Object.keys(outgoing).length === 0" class="flex justify-center py-4">
            <p>No outgoing transfers</p>
          </div>
          <v-pagination :length="item_list.pagin_out?.total_pages" active-color="tertiary" v-model="page_out"
            :total-visible="5" @update:model-value="fetchItemList()">
          </v-pagination>
        </v-tabs-window-item>
        <v-tabs-window-item value="done" class="d-flex flex-column ga-2">
          <div v-for="(value, index) in done">
            <v-expansion-panels class="border">
              <v-expansion-panel>
                <template v-slot:title>
                  <div class="flex justify-between w-3/4">
                    <div class="flex items-center gap-2 w-1/4 ">
                      <div class="gap-2 flex flex-col">
                        <v-icon v-if="!value.completion_status" color="tertiary" size="xxx-large">mdi
                          mdi-truck-fast-outline</v-icon>
                        <v-icon v-else color="primary" size="xxx-large">mdi mdi-package</v-icon>
                      </div>
                      <div class="gap-2 flex flex-col">
                        <p>Transfer Number</p>
                        <p class=" uppercase">{{ value.transaction_number }}</p>
                      </div>
                    </div>
                    <div class="gap-2 flex flex-col w-1/4 justify-center">
                      <p>Transfer Date</p>
                      <p>{{ new Date(value.transaction_date).toLocaleString() }}</p>
                    </div>
                    <div class="gap-2 flex flex-col w-1/4 justify-center">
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
                    <div class="gap-2 flex flex-col w-1/4 justify-center">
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
                  <p class="text-c-secondary">ITEMIZED LIST</p>
                  <v-data-table :headers="header_detail" :items="value?.detail_list" hide-default-footer>
                    <template #item.singular_price="{ item }">
                      {{ Number(item.singular_price)?.toLocaleString('id-ID', {
                        style: 'currency', currency: 'IDR',
                        trailingZeroDisplay: 'stripIfInteger'
                      }) }}
                    </template>
                  </v-data-table>
                </template>
              </v-expansion-panel>
            </v-expansion-panels>
          </div>
          <div v-if="Object.keys(done).length === 0" class="flex justify-center py-4">
            <p>No completed transfers</p>
          </div>
          <v-pagination :length="item_list.pagin_done?.total_pages" active-color="tertiary" v-model="page_done"
            :total-visible="5" @update:model-value="fetchItemList()">
          </v-pagination>
        </v-tabs-window-item>
      </v-tabs-window>
    </div>

  </div>

</template>