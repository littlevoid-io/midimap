// The version of the messages this page was built for (`protocolVersion` of `spec/protocol.json`) and the one the host
// speaks, from its `welcome`. Until a welcome of this version the page applies no other message of the host.
import { computed, ref } from 'vue'
import { protocolVersion } from '../../../spec/protocol.json'

export const BUILT = protocolVersion
// The version of the host's last welcome; null before one and after the host is gone.
export const spoken = ref<number | null>(null)
// The host speaks this page's version.
export const understood = computed(() => spoken.value === BUILT)
// The host speaks another version: an error, the page shows only that.
export const mismatched = computed(() => spoken.value !== null && spoken.value !== BUILT)
