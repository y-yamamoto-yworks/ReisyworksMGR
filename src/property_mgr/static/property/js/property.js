/*
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
*/

function createPropertyVue(activePage, lat, lng) {
    return Vue.createApp({
        delimiters: ["[[", "]]"],
        data() {
            return {
                activeTabPage: activePage || 'main_page',
                zoom: 17,
                center: L.latLng(lat || 0, lng || 0),
                url: 'https://{s}.tile.osm.org/{z}/{x}/{y}.png',
                attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
                map: null,
                marker: null,
            };
        },
        mounted: function() {
            this.changeActivePage();
        },
        methods: {
            changeTabPage: function(pageName, event) {
                this.activeTabPage = pageName;
                this.changeActivePage();
            },
            changeActivePage: function() {
                let tabRef = this.activeTabPage + "_tab";
                let item = this.$refs[tabRef];
                if (item && item.parentNode) {
                    let items = item.parentNode.querySelectorAll(":scope > li");
                    for (let i = 0; i < items.length; i++) {
                        items[i].className = items[i].className.replace("active", "").trim();
                    }
                    item.className = item.className + " active";
                }

                // 所在地タブの場合は地図を初期化
                if (this.activeTabPage === 'location_page') {
                    this.$nextTick(function() {
                        this.initMap(lat, lng);
                    });
                }
            },
            initMap: function(lat, lng) {
                if (lat > 0 && lng > 0) {
                    var mapEl = document.getElementById('id_map');
                    if (!mapEl) return;

                    if (this.map) {
                        this.map.remove();
                        this.map = null;
                    }
                    this.map = L.map('id_map').setView([lat, lng], this.zoom);
                    L.tileLayer(this.url, {
                        attribution: this.attribution
                    }).addTo(this.map);
                    this.marker = L.marker([lat, lng]).addTo(this.map);
                }
            }
        }
    }).mount("#data-detail");
}
