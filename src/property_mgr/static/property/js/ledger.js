/*
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
*/

function createLedgerVue(lat, lng) {
    return Vue.createApp({
        delimiters: ["[[", "]]"],
        data() {
            return {
                zoom: 16,
                center: L.latLng(lat, lng),
                url: 'https://{s}.tile.osm.org/{z}/{x}/{y}.png',
                attribution: '© <a href="https://osm.org/copyright">OpenStreetMap</a> contributors',
                marker: null,
                map: null,
            };
        },
        mounted: function(event) {
            if (lat > 0 && lng > 0) {
                var mapEl = document.getElementById('id_map');
                if (!mapEl) return;
                this.map = L.map('id_map').setView([lat, lng], this.zoom);
                L.tileLayer(this.url, {
                    attribution: this.attribution
                }).addTo(this.map);

                this.marker = L.marker([lat, lng]);
                this.marker.addTo(this.map);
            }
        },
        methods: {
        },
    }).mount("#contents");
}
