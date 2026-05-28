<script setup>
import { useAuthStore } from '@/stores/auth';
const authStore = useAuthStore()
const props = defineProps({
  item: {
    type: Object,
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
const emit = defineEmits(['close'])

const changeType = (opt) => {
  type.value = opt
}

const submitTransaction = async () => {
  const payload = {
    transaction_type: type.value, // 'in' | 'out' | 'transfer'
    source_warehouse: type.value === 'in' ? null : authStore.warehouseid, // Diambil jika type 'out' atau 'transfer'
    destination_warehouse: type.value === 'in' ? authStore.warehouseid :(warehouse_pick.value || null), // Diambil dari select-box pilihan staff
    items: [
      {
        product_id: props.item?.product?.id,
        count: order.value,
        singular_price: props.item?.product?.buy_price
      }
    ]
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


</script>

<template>
  <v-card class="mx-auto" width="30rem">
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
        <div class="w-1/2">
          <p>SKU</p>
          <p class="border border-zinc-400! p-2 rounded">{{ props.item?.product?.sku }}</p>
        </div>
        <div class="w-1/2 ">
          <p>Product Name</p>
          <p class="border p-2 border-zinc-400! rounded truncate">{{ props.item?.product?.product_name }}</p>
        </div>
      </div>
      <div class="flex justify-between gap-3">
        <div class="w-1/2 d-flex align-center gap-1">
          <div>
            <p>Order</p>
            <v-number-input :reverse="false" controlVariant="stacked" :hideInput="false" inset hide-details
              variant="outlined" density="comfortable" v-model="order" :min="0"></v-number-input>
            <p v-if="order < 0" class="text-red text-sm">*no less than 0</p>
            <p v-if="order > props.item?.current_stock && type === 'out'" class="text-red text-sm">*more than Stock</p>
          </div>
          <div v-if="type == 'out'" class="d-flex flex-column justify-center">
            <p>Stock</p>
            <p class=" text-lg text-center py-2">/ {{ props.item?.current_stock }}</p>
          </div>
        </div>
        <div class="w-1/2 overflow-clip!">
          <p>Supplier Name</p>
          <p class="border p-2 rounded border-zinc-400! truncate">{{ props.item?.product?.supplier_name }}</p>
        </div>
      </div>
      <div v-if="type === 'transfer'">
        <p>Destinantion Warehouse</p>
        <v-autocomplete clearable :items="props.warehouse_list" v-model="warehouse_pick" :item-title="item => item ? `${item.warehouse_name} - ${item.city} ` : ''"
          item-value="id" variant="outlined" placeholder="Pilih Gudang" density="comfortable"></v-autocomplete>
      </div>

      <div class="flex gap-4 justify-end">
        <v-btn @click="emit('close')">Cancel</v-btn>
        <v-btn
        @click.prevent="submitTransaction()"
        :disabled="order < 0 || (order > props.item?.current_stock && type === 'out') || (!warehouse_pick && type === 'transfer') || (authStore.warehouseid == warehouse_pick)"
        color="primary"
        >Process Transaction</v-btn>
      </div>
    </v-card-text>
  </v-card>
</template>