/*
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
*/

function createEditPropertyLocationVue(
    key,                // APIキー
    prefId,             // 都道府県ID
    cityId,             // 市区町村ID
    townAddress,        // 町域住所
    townName,           // 町域名（ポータル用）
    areaId,             // エリアID
    elementarySchoolId, // 小学校区ID
    juniorHighSchoolId, // 中学校区ID
    railwayId1,         // 沿線ID1
    stationId1,         // 駅ID1
    railwayId2,         // 沿線ID2
    stationId2,         // 駅ID2
    railwayId3,         // 沿線ID3
    stationId3          // 駅ID3
) {
    if (key) {
        axios.defaults.headers.common['X-Api-Key'] = key;
    }

    return Vue.createApp({
        delimiters: ["[[", "]]"],
        data() {
            return {
                key: key,
                pref: prefId,
                city: cityId,
                townAddress: townAddress,
                townName: townName,
                area: areaId,
                elementarySchool: elementarySchoolId,
                juniorHighSchool: juniorHighSchoolId,
                railway1: railwayId1,
                station1: stationId1,
                railway2: railwayId2,
                station2: stationId2,
                railway3: railwayId3,
                station3: stationId3,
            };
        },
        mounted: function(event) {
            this.reloadCities();
            this.reloadAreas();
            this.reloadElementarySchools();
            this.reloadJuniorHighSchools();
            this.reloadStations1();
            this.reloadStations2();
            this.reloadStations3();

            const form = document.querySelector('#data-form form');
            if (form) {
                form.addEventListener('keydown', function(e) {
                    if (e.key === 'Enter') {
                        const tagName = e.target.tagName;
                        const type = e.target.type;
                        if (tagName !== 'TEXTAREA' && tagName !== 'A' && type !== 'submit' && type !== 'button') {
                            e.preventDefault();
                        }
                    }
                });
            }
        },
        methods: {
            searchAddress: function(event) {
                // 郵便番号から住所情報を取得
                let postalCode = this.$refs.postal_code.value.trim();
                if (postalCode !== "") {
                    let that = this;
                    axios.get("/api/postal_code/" + encodeURIComponent(postalCode))
                        .then(function(res) {
                            let item = res.data;
                            that.pref = item.pref.id;
                            that.city = item.city.id;
                            that.townAddress = item.town_name;
                            that.townName = item.town_name;

                            that.reloadAreas();
                            that.reloadElementarySchools();
                            that.reloadJuniorHighSchools();
                        })
                        .catch(function(error) {
                            alert("郵便番号データの取得に失敗しました。");
                        });
                }
            },
            changePref: function(event) {
                // 都道府県変更時
                this.reloadCities();
            },
            changeCity: function(event) {
                // 市区町村変更時
                this.area = 0;
                this.elementarySchool = 0;
                this.juniorHighSchool = 0;

                this.reloadAreas();
                this.reloadElementarySchools();
                this.reloadJuniorHighSchools();
            },
            changeRailway1: function(event) {
                this.station1 = 0;
                this.reloadStations1();
            },
            changeRailway2: function(event) {
                this.station2 = 0;
                this.reloadStations2();
            },
            changeRailway3: function(event) {
                this.station3 = 0;
                this.reloadStations3();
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

                // 選択値を明示的に要素へ設定
                if (value !== undefined && value !== null) {
                    elm.value = value.toString();
                }
            },
            reloadCities: function() {
                if (this.pref !== 0 && this.pref !== "") {
                    let that = this;
                    axios.get("/api/cities/" + this.pref)
                        .then(function(res) {
                            that.reloadSelectOptions(that.$refs.city, res.data, that.city);
                        })
                        .catch(function(error) {
                            alert("市区町村データの取得に失敗しました。");
                        });
                }
            },
            reloadAreas: function() {
                if (this.city !== 0 && this.city !== "") {
                    let that = this;
                    axios.get("/api/areas/" + this.city)
                        .then(function(res) {
                            that.reloadSelectOptions(that.$refs.area, res.data, that.area);
                        })
                        .catch(function(error) {
                            alert("エリアデータの取得に失敗しました。");
                        });
                }
            },
            reloadElementarySchools: function() {
                if (this.city !== 0 && this.city !== "") {
                    let that = this;
                    axios.get("/api/elementary_schools/" + this.city)
                        .then(function(res) {
                            that.reloadSelectOptions(that.$refs.elementary_school, res.data, that.elementarySchool);
                        })
                        .catch(function(error) {
                            alert("小学校区データの取得に失敗しました。");
                        });
                }
            },
            reloadJuniorHighSchools: function() {
                if (this.city !== 0 && this.city !== "") {
                    let that = this;
                    axios.get("/api/junior_high_schools/" + this.city)
                        .then(function(res) {
                            that.reloadSelectOptions(that.$refs.junior_high_school, res.data, that.juniorHighSchool);
                        })
                        .catch(function(error) {
                            alert("中学校区データの取得に失敗しました。");
                        });
                }
            },
            reloadStations: function(elm, railway, station) {
                if (railway !== 0 && railway !== "") {
                    let that = this;
                    axios.get("/api/stations/" + railway)
                        .then(function(res) {
                            that.reloadSelectOptions(elm, res.data, station);
                        })
                        .catch(function(error) {
                            alert("駅データの取得に失敗しました。");
                        });
                }
            },
            reloadStations1: function() {
                this.reloadStations(this.$refs.station1, this.railway1, this.station1);
            },
            reloadStations2: function() {
                this.reloadStations(this.$refs.station2, this.railway2, this.station2);
            },
            reloadStations3: function() {
                this.reloadStations(this.$refs.station3, this.railway3, this.station3);
            },
        }
    }).mount("#data-form");
}
