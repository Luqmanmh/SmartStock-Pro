<script setup>
import { useAuthStore } from '@/stores/auth';
const authStore = useAuthStore()
const props = defineProps({
  item_count: {
    type: Number,
  },
  warehouse_list: {
    type: Object,
  }
})
const api = useApi()
const isloading = ref(true)

const order = ref(0)
const type = ref('in')
const warehouse_pick = ref('')
const item_picks = ref([])
const item_pick = ref('')
const item_list = ref([])
const product_list = ref([])
const emit = defineEmits(['close'])

const changeType = (opt) => {
  type.value = opt
}

const handleItemPicks = (id) => {
  let item = {}
  // console.log('id:', id, '| type:', typeof id, '| Number(id):', Number(id))
  // console.log('all ids in list:', item_list.value.data?.map(s => s.id))
  // console.log(item_list.value.data)
  // console.log(id)
  const picked = product_list.value.find(stuff => stuff.id == id)
  const isAlreadyPicked = item_picks.value.some(
    item => item.product_id === picked?.id
  )

  if (isAlreadyPicked) {
    console.warn("Item ini sudah ada di daftar pilihan!")
    item_pick.value = null
    return
  }

  item_picks.value.push({
    product_id: picked.id,
    count: 0, 
    singular_price: picked.buy_price || 0
  })
  item_pick.value = null
}

const handleRemove = (idx) =>{
  item_picks.value.splice(idx, 1)
}

const getCurrentStock = (productId) => {
  const picked = item_list.value.data?.find(
    stuff => stuff.product?.id == productId
  )

  return picked?.current_stock ?? 9999999
}

const fetchItemList = async () => {
  let error = false
  try {
    isloading.value = true
    item_list.value = await api('warehouse/itemlist', {
      method: 'GET', query: {
        page_len: props.item_count,
        page: 1
      }
    })
    // transferDialog.value = Object.fromEntries(
    //   item_list.value?.data?.map(element => [element.id, false])
    // )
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
const fetchProductList = async () => {
  let error = false
  try {
    isloading.value = true
    product_list.value = await api('product/list', {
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

const submitTransaction = async () => {
  const payload = {
    transaction_type: type.value, // 'in' | 'out' | 'transfer'
    source_warehouse: type.value === 'in' ? null : authStore.warehouseid, // Diambil jika type 'out' atau 'transfer'
    destination_warehouse: type.value === 'in' ? authStore.warehouseid : (warehouse_pick.value || null), // Diambil dari select-box pilihan staff
    items: item_picks.value
  }

  try {
    const res = await api('transaction/create', {
      method: 'POST',
      body: payload
    })
    alert('Transfer dibuat')
    emit('close') // Tutup dialog terpusat Anda
  } catch (err) {
    alert(err.response._data.error || 'Gagal menyimpan transaksi')
    console.log(err.response._data.error)
  }
}

onMounted(async () => {
  await Promise.all([
    fetchItemList(),
    fetchProductList()
  ])
  console.log(product_list.value)
})

</script>

<template>
  <v-card class="mx-auto" width="40rem">
    <template v-slot:title>
      <span class="">New Inventory Transaction</span>
    </template>

    <v-card-text class="bg-natural pt-4 d-flex flex-column ga-8">
      <div>
        <p>transaction type</p>
        <div class="w-full border border-zinc-400! rounded">
          <v-btn @click="changeType('in')" variant="flat" width="33%" :color="type === 'in' ? 'primary' : 'white'">Stock
            In</v-btn>
          <v-btn @click="changeType('out')" variant="flat" width="33%"
            :color="type === 'out' ? 'primary' : 'white'">Stock
            Out</v-btn>
          <v-btn @click="changeType('transfer')" variant="flat" width="34%"
            :color="type === 'transfer' ? 'primary' : 'white'">Transfer</v-btn>
        </div>
      </div>
      <div class="flex justify-between gap-3">
        <v-autocomplete clearable :items="product_list" v-model="item_pick"
          :item-title="item => item ? `${item.sku} - ${item.product_name} ` : ''" item-value="id"
          @update:model-value="handleItemPicks" variant="outlined" placeholder="Pilih Barang" density="comfortable"
          hide-details></v-autocomplete>
      </div>
      <div>
        <p class="mb-2">items:</p>
        <div class="max-h-64 overflow-y-scroll w-full">
          <div v-for="(items, index) in item_picks">
            <div class="flex justify-between gap-2 items-center my-4">
              <p>
                {{
                  (() => {
                    const picked = product_list.find(
                      stuff => stuff.id == items.product_id
                    )
  
                    return picked
                      ? `${picked.sku} - ${picked.product_name}`
                      : ''
                  })()
                }}
              </p>
              <div class="flex items-center">
                <div class="w-2/3">
                <v-number-input :reverse="false" controlVariant="stacked" :hideInput="false" inset hide-details
                  variant="outlined" density="compact" v-model="items.count" :min="0" :max="getCurrentStock(items.product_id)"></v-number-input>
                </div>
                <v-btn variant="flat" size="small" @click="handleRemove(index)"><v-icon size="x-large">mdi mdi-close-circle-outline</v-icon></v-btn>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div v-if="type === 'transfer'">
        <p>Destinantion Warehouse</p>
        <v-autocomplete clearable :items="props.warehouse_list" v-model="warehouse_pick"
          :item-title="item => item ? `${item.warehouse_name} - ${item.city} ` : ''" item-value="id" variant="outlined"
          placeholder="Pilih Gudang" density="comfortable"></v-autocomplete>
      </div>

      <div class="flex gap-4 justify-end">
        <v-btn @click="emit('close')">Cancel</v-btn>
        <v-btn @click.prevent="submitTransaction()"
          :disabled="item_picks.find(item => item.count == 0) || (order > props.item?.current_stock && type === 'out') || (!warehouse_pick && type === 'transfer') || (authStore.warehouseid == warehouse_pick)"
          color="primary">Process Transaction</v-btn>
      </div>
    </v-card-text>
  </v-card>
</template>