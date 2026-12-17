/*
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
*/

function createCreatePropertyLocationVue(
    key,        // APIキー
    prefId,     // 初期都道府県ID
    cityId,     // 初期市区町村ID
    areaId,     // 初期エリアID
    townAddress // 初期町名
) {
    if (key) {
        axios.defaults.headers.common['X-Api-Key'] = key;
    }

    return Vue.createApp({
        delimiters: ["[[", "]]"],
        data() {
            return {
                key: key,
                pref: prefId || 0,
                city: cityId || 0,
                area: areaId || 0,
                townAddress: townAddress || "",
            };
        },
        mounted: function(event) {
            this.reloadCities();
            this.reloadAreas();
        },
        methods: {
            searchAddress: function(event) {
                // 郵便番号から住所情報を取得
                let postalCode = this.$refs.postal_code.value.trim();
                if (postalCode !== "") {
                    let that = this;
                    axios.get("/api/postal_code/" + postalCode)
                        .then(function(res) {
                            let item = res.data;
                            that.pref = item.pref.id;
                            that.city = item.city.id;
                            that.townAddress = item.town_name;

                            // 都道府県変更に伴う市区町村の取得
                            if (that.pref !== 0 && that.pref !== "" && that.pref !== null) {
                                axios.get("/api/cities/" + that.pref)
                                    .then(function(citiesRes) {
                                        that.reloadSelectOptions(that.$refs.city, citiesRes.data, that.city);
                                        // 市区町村確定後にエリアを取得
                                        that.reloadAreas();
                                    });
                            }
                        })
                        .catch(function(error) {
                            alert("郵便番号データの取得に失敗しました。");
                        });
                }
            },
            changePref: function(event) {
                // 都道府県変更時：市区町村・エリアをリセットして再読み込み
                this.city = 0;
                this.area = 0;
                this.reloadCities();
                this.reloadAreas();
            },
            changeCity: function(event) {
                // 市区町村変更時：エリアをリセットして再読み込み
                this.area = 0;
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
                    if (option.value === value.toString()) {
                        option.selected = true;
                    }
                    elm.appendChild(option);
                }
            },
            reloadCities: function() {
                if (this.pref !== 0 && this.pref !== "" && this.pref !== null) {
                    let that = this;
                    axios.get("/api/cities/" + this.pref)
                        .then(function(res) {
                            that.reloadSelectOptions(that.$refs.city, res.data, that.city);
                        })
                        .catch(function(error) {
                            alert("市区町村データの取得に失敗しました。");
                        });
                } else {
                    this.reloadSelectOptions(this.$refs.city, [], 0);
                }
            },
            reloadAreas: function() {
                if (this.city !== 0 && this.city !== "" && this.city !== null) {
                    let that = this;
                    axios.get("/api/areas/" + this.city)
                        .then(function(res) {
                            that.reloadSelectOptions(that.$refs.area, res.data, that.area);
                        })
                        .catch(function(error) {
                            alert("エリアデータの取得に失敗しました。");
                        });
                } else {
                    this.reloadSelectOptions(this.$refs.area, [], 0);
                }
            }
        }
    }).mount("#create-form");
}
