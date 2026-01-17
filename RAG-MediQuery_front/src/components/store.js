import { reactive } from 'vue'

export const store = reactive({
    ready: false,
    increment() {
        this.count++
    }
})