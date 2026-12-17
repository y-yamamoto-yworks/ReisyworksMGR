/*
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
*/

function createSearchPropertyVue(
    key,
    defaultPrefId,
    activeStatusIds,
    brokerageTypeIds,
    propertyPublishTypeIds,
    isSearched,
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
                pref: defaultPrefId || "0",
                city: "0",
                area: "0",
                railway: "0",
                station: "0",
            };
        },
        mounted: function() {
            this.loadConditions();
            if (isSearched) {
                this.$nextTick(function() {
                    const target = document.getElementById('search-button-area');
                    if (target) {
                        const nav = document.querySelector('nav.fixed-top');
                        const offset = nav ? nav.offsetHeight + 10 : 70;
                        const top = target.getBoundingClientRect().top + window.scrollY - offset;
                        window.scrollTo({ top: Math.max(0, top), behavior: 'smooth' });
                    }
                });
            }
        },
        methods: {
            submit: function() {
                this.saveConditions();
            },
            clearConditions: function() {
                localStorage.removeItem('search_property_conditions');

                this.pref = this.defaultPref;
                this.city = "0";
                this.area = "0";
                this.reloadCities();
                this.reloadAreas();

                this.railway = "0";
                this.station = "0";
                this.reloadStations();
                if (this.$refs.station_time) {
                    this.$refs.station_time.value = "";
                }

                for (let name of ["is_land", "is_house", "is_condo", "is_business"]) {
                    if (this.$refs[name]) this.$refs[name].checked = true;
                }
                for (let name of ["is_owner_change", "has_parking"]) {
                    if (this.$refs[name]) this.$refs[name].checked = false;
                }

                document.querySelectorAll('input[name="property_statuses"]').forEach(el => {
                    el.checked = activeStatusIds.includes(el.value);
                });
                document.querySelectorAll('input[name="brokerage_types"]').forEach(el => {
                    el.checked = brokerageTypeIds.includes(el.value);
                });
                document.querySelectorAll('input[name="property_publish_types"]').forEach(el => {
                    el.checked = propertyPublishTypeIds.includes(el.value);
                });

                for (let name of [
                    "name", "town_name", "lower_build_year", "upper_build_year",
                    "seller_name", "registered_holder_name", "property_no",
                    "lower_price", "upper_price",
                    "lower_land_area", "upper_land_area",
                    "lower_living_area", "upper_living_area",
                    "lower_room_count", "upper_room_count",
                ]) {
                    if (this.$refs[name]) this.$refs[name].value = "";
                }
                if (this.$refs.department) this.$refs.department.value = "0";
                if (this.$refs.staff) this.$refs.staff.value = "0";
            },
            changePref: function() {
                this.city = "0";
                this.area = "0";
                this.reloadCities();
                this.reloadAreas();
            },
            changeCity: function() {
                this.area = "0";
                this.reloadAreas();
            },
            changeRailway: function() {
                this.station = "0";
                this.reloadStations();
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
                let prefVal = this.pref || "0";
                let that = this;
                axios.get("/api/cities/" + prefVal)
                    .then(function(res) {
                        that.reloadSelectOptions(that.$refs.city, res.data, that.city);
                    })
                    .catch(function() {
                        alert("市区町村データの取得に失敗しました。");
                    });
            },
            reloadAreas: function() {
                let cityVal = this.city || "0";
                let that = this;
                axios.get("/api/areas/" + cityVal)
                    .then(function(res) {
                        that.reloadSelectOptions(that.$refs.area, res.data, that.area);
                    })
                    .catch(function() {
                        alert("エリアデータの取得に失敗しました。");
                    });
            },
            reloadStations: function() {
                let railwayVal = this.railway || "0";
                let that = this;
                axios.get("/api/stations/" + railwayVal)
                    .then(function(res) {
                        that.reloadSelectOptions(that.$refs.station, res.data, that.station);
                    })
                    .catch(function() {
                        alert("駅データの取得に失敗しました。");
                    });
            },
            loadConditions: function() {
                try {
                    let conditions = JSON.parse(localStorage.getItem('search_property_conditions'));
                    if (conditions && conditions.pref !== undefined) {
                        this.pref = conditions.pref;
                        this.city = conditions.city || "0";
                        this.area = conditions.area || "0";
                        this.railway = conditions.railway || "0";
                        this.station = conditions.station || "0";
                    }
                } catch (e) {
                    localStorage.removeItem('search_property_conditions');
                }
                this.reloadCities();
                this.reloadAreas();
                this.reloadStations();
            },
            saveConditions: function() {
                let conditions = {
                    pref: this.pref,
                    city: this.city,
                    area: this.area,
                    railway: this.railway,
                    station: this.station,
                };
                localStorage.setItem('search_property_conditions', JSON.stringify(conditions));
            },
        },
    }).mount("#search-conditions-form");
}
