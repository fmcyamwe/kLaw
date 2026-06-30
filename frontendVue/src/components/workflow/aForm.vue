
<template>
<div class="card justify-center">
  <ScrollPanel style="width: 100%; height: 100%">
  <!--:resolver 300px sm:w-56 ..umm v-slot? v-slot="$form" >meh not used -->
    <Form @submit="onFormSubmit" class="flex flex-col gap-4 w-full ">
        <!--<FormField v-slot="$field" name="username" initialValue="" class="flex flex-col gap-1">
            <input type="text" placeholder="Username" :class="[{ error: $field?.invalid }]" v-bind="$field.props" />
            <Message v-if="$field?.invalid" severity="error" size="small" variant="simple">{{ $field.error?.message }}</Message>
        </FormField>
        <FormField v-slot="$field" name="password" initialValue="" class="flex flex-col gap-1">
            <input v-model="$field.value" type="password" placeholder="Password" :class="[{ error: $field?.invalid }]" @input="$field.onInput" @blur="$field.onBlur" @change="$field.onChange" />
            <Message v-if="$field?.invalid" severity="error" size="small" variant="simple">{{ $field.error?.message }}</Message>
        </FormField>-->

      <div v-if="toComplete.length > 0">
        <template v-for="item in toComplete" :key="item.index">
          <!--<input type="text" :placeholder=item.label :name="item.label" /> -->
          <!--<FormField v-slot="$field" :name="item.field" initialValue="" class="flex flex-col gap-1">
            <input type="text" :placeholder="item.field" v-bind="$field.props" />
            <InputText type="text" :placeholder="item.field" v-bind="$field.props" />
            <!--<Message v-if="$field?.invalid" severity="error" size="small" variant="simple">{{ $field.error?.message }}</Message>
          </FormField>  using manually built .id makes for ugly keys -->

          <FormField v-slot="$field" :name="item.index" initialValue="" class="flex flex-col gap-1">
            <FloatLabel>
              <InputText :id="item.index" v-bind="$field.props" fluid/>
              <label :for="item.index">
                {{classyLabel(item.field)}}
              </label>
            </FloatLabel>  
          </FormField>
          <Divider/>
        </template>
      </div>

      <Button type="submit" severity="secondary" label="Save" raised />
    </Form> 
  </ScrollPanel> 
 </div>
</template>

<style scoped>
  input {
    width: 100%;
    color: var(--p-inputtext-color);
    background: var(--p-inputtext-background);
    border: 1px solid var(--p-inputtext-border-color);
  }

  input.error {
    border-color: var(--p-inputtext-invalid-border-color);
  }
</style>

<script setup>
  import { ref, watchEffect  } from 'vue';
  //import { zodResolver } from '@primevue/forms/resolvers/zod';
  //import { z } from 'zod';
  import { useToast } from 'primevue/usetoast';
  import { $ref } from 'vue/macros'

  const toast = useToast();

  const passed = defineProps(['inputs']);
  const emit = defineEmits(['saveInputInfo'])

  const allFields= $ref([]) //can be proxy? also no need to access with .value? >>seems can...//ref([]);
  const toComplete = ref([]);

  /*const resolver = zodResolver( //hopefully not requiered esti
      z.object({
          username: z.string().min(1, { message: 'Username is required.' }),
          password: z.string().min(1, { message: 'Password is required.' })
      })
  );*/
  let maxlabel = 50;

  watchEffect(() => {
    //console.log("watchEffect::aForm", passed?.inputs)
    allFields.value = passed?.inputs //umm wont bork with using .value ? >>huh no issue
  });

  watchEffect(() => { 
    toComplete.value = constructFormFields()
    //console.log("constructFormFields::aForm",toComplete.value ) 
  })


  function constructFormFields() {
    let e = [] 
    //invoked at any change in parent... cause source of toEdit in parent gets real-time updated by user
    //also should order by index methink..meh in the end gets ordered at some point?

    //passed?.inputs == null || 
    if (Object.keys(allFields.value).length === 0) { return [] }
    
    allFields.value.forEach((item, index, array) => {
      // oldie already done in parent
      //e.push({
      //  id:item?.index+"."+item?.field, //just in case field are named the same...index should be unique...prolly...use this field in inputText? >>nope make for ugly object keys
      //  index:item?.index,
      //  field:item?.field,
      //})
      e.push({...item,id:Number(item?.index) }) // just id to be picked up on form submit...
    });

    return e
  }

  //called lots but should try and make labell shorter with ellipsis
  //umm not too much calculations tho?
  function classyLabel(attr) { 
    //console.log("classyLabel...no color",attr, attr.length)
    let newish = (attr.length > maxlabel) ? attr.slice(0, maxlabel - 1) + '…' : attr;
    // /(love)/i.test(str)
    if(newish){
      return newish.replaceAll("(*", "").replaceAll("(_", "").replaceAll("*)", "").replaceAll("_)", "")
      //.replace( /_/g, ":" ).
    }
    return newish
  }

  const onFormSubmit = ({ values, states, valid }) => {//f
    //console.log("onFormSubmit::aForm", f)//valid, values, states)
    //bon values seeem to be best...
    // ///passes as object key what inputText.id is linked to so better to transform before emitting up
    //let valid = f.valid
    //let values = f.values
    //let states = f.states
    //console.log("onFormSubmit::aForm__ATE", valid, values, states)
    //::ALSO keeps past state when back nav and that's why gotta filter before submitting to parent
    if (!valid) {
      toast.add({ severity: 'error', summary: 'Form is Not valid :(', life: 3000 });
      //would !valid even occur? > nope as dont do any validation
      console.log("onFormSubmit::ERROR?", valid, values, states)
      return 
    }

    let hasEmpty = [] //just sanity check no empty stuff... 
    let obj = []
    //for (const [key, value] of Object.entries(values)) {
    for (let k of Object.keys(values)) { //huh so values are still saved even when toDyna had stuff removed smh..toTest** now with watchEffect
      let hasField = (toComplete.value.filter(item => item.index == k)[0])?.field ?? ""
      //let hasFielda = (toComplete.value.filter(item => item.id == k)[0])?.field ?? ""
      //let another = toComplete.value.find(item => item.index == k) //prolly better than filter..
      //console.log("onFormSubmit::another!?", another,"then >",hasField,"\nFinally ",hasFielda) 
      if (hasField != ""){
        values[k] != "" ?
        obj.push({
          index:k,
          field:hasField,//(toDyna.value.filter(item => item.index == k)[0])?.field ?? "" , //ouf can def bork here..is this needed even?!! >>yup as can used to filter out removed stuff above!
          answer:values[k]
        }) : 
        hasEmpty.push({
          field:hasField,
          value:values[k]
        })   
      } else {
        //this be the fields that get left out when user did some nav back to update selection
        //does toDyna not get reset** is it cause of destructuring when passing down? 
        ////>>actually that triggers watchEffect too much even when no change...for every render! >>SO no need to destructure ref array when passing it as prop
        // good tho as dont use explicit doSave btn in myListBox...no need for canMoveOn() in aStepper in second step!!
        //umm but maybe causing more issue with too much reactiveness? meh better that than not...
        console.log("onFormSubmit::EMPTY!?", k, "another",k, hasField,values[k])
      }
    }

    if (hasEmpty.length > 0 ){
      //console.log("onFormSubmit::INVALID STUFF!!",valid, hasEmpty)
      toast.add({ severity: 'error', summary: 'Form has empty fields!!', life: 3000 });
      return //cant disable submit btn without those resolver to validate smh
    }

    toast.add({ severity: 'success', summary: 'Form is submitted.', life: 3000 });
    //console.log("onFormSubmit::aForm", obj, toDyna.value)
    emit('saveInputInfo', obj) //oldie >>values 
  };

</script>

