/*
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
*/

function createSearchNameAreaVue(
    key,
    defaultPrefId,
    defaultName,
    prefId,
    cityId,
    areaId,
) {
    if (key) {
        axios.defaults.headers.common['X-Api-Key'] = key;
    }

    return Vue.createApp({
        delimiters: ["[[", "]]"],
        data() {
            return {
                key: key,
                defaultPref: defaultPrefId || "0",
                name: defaultName || "",
                pref: prefId || defaultPrefId || "0",
                city: cityId || "0",
                area: areaId || "0",
            };
        },
        mounted: function(event) {
            this.reloadCities();
            this.reloadAreas();
        },
        methods: {
            clearConditions: function(event) {
                this.name = "";
                this.pref = this.defaultPref;
                this.city = "0";
                this.area = "0";
                this.reloadCities();
                this.reloadAreas();
            },
            changePref: function(event) {
                this.city = "0";
                this.area = "0";
                this.reloadCities();
                this.reloadAreas();
            },
            changeCity: function(event) {
                this.area = "0";
                this.reloadAreas();
            },
            reloadSelectOptions: function(elm, items, value) {
                if (!elm || !items) return;

                let elm_options = elm.querySelectorAll("option");
                for (let i = elm_options.length - 1; i >= 0; i--) {
                    elm_options[i].remove();
                }

                for (let i = 0; i < items.length; i++) {
                    let option = document.createElement("option");
                    option.text = items[i].name;
                    option.value = items[i].id;
                    if (option.value === (value ? value.toString() : "0")) {
                        option.selected = true;
                    }
                    elm.appendChild(option);
                }

                if (value !== undefined && value !== null) {
                    elm.value = value.toString();
                }
            },
            reloadCities: function() {
                let that = this;
                let prefVal = this.pref || "0";
                axios.get("/api/cities/" + prefVal)
                    .then(function(res) {
                        that.reloadSelectOptions(that.$refs.city, res.data, that.city);
                    })
                    .catch(function(error) {
                        alert("市区町村データの取得に失敗しました。");
                    });
            },
            reloadAreas: function() {
                let that = this;
                let cityVal = this.city || "0";
                axios.get("/api/areas/" + cityVal)
                    .then(function(res) {
                        that.reloadSelectOptions(that.$refs.area, res.data, that.area);
                    })
                    .catch(function(error) {
                        alert("エリアデータの取得に失敗しました。");
                    });
            },
        },
    }).mount("#search-conditions-form");
}
