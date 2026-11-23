import { createApp } from 'vue'
import App from './App.vue'
import './styles.css'
import { watchDrags } from './state/drag'
import { connect } from './state/host'
import { watchKeys } from './state/keys'
import { watchLasso } from './state/lasso'
import { closed } from './state/panel'
import { receive } from './state/messages'
import { watchReorder } from './state/reorder'

createApp(App).mount('#app')
watchDrags()
watchLasso()
watchReorder()
watchKeys()
connect(receive, closed)
