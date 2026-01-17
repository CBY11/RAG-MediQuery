<template>
  <div class="cby_test">
    <h1>This is a test component</h1>
    <h1>性别：{{gender}}</h1>
    <h1>年龄：{{age}}</h1>
    <button @click="showTel">点击查看电话号码</button>
  </div>

</template>

<script>
export default  {
  name: "cby_test",
  data() {
    return {
      gender: "male",
      age: 25,
    }
  },
  methods: {
    showTel() {
      alert("电话号码：13812345678")
    }
  }
}
</script>

<style scoped>

</style>