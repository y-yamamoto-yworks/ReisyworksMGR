/*
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
*/

function createSearchForPropertyStatusCheckVue(
    key,
    defaultPrefId,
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
                localStorage.removeItem('search_for_property_status_check_conditions');

                this.pref = this.defaultPref;
                this.city = "0";
                this.reloadCities();

                for (let name of ["is_land", "is_house", "is_condo", "is_business"]) {
                    if (this.$refs[name]) this.$refs[name].checked = true;
                }
                for (let name of ["town_name", "building_name"]) {
                    if (this.$refs[name]) this.$refs[name].value = "";
                }
            },
            changePref: function() {
                this.city = "0";
                this.reloadCities();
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
            loadConditions: function() {
                try {
                    let conditions = JSON.parse(localStorage.getItem('search_for_property_status_check_conditions'));
                    if (conditions && conditions.pref !== undefined) {
                        this.pref = conditions.pref;
                        this.city = conditions.city || "0";
                    }
                } catch (e) {
                    localStorage.removeItem('search_for_property_status_check_conditions');
                }
                this.reloadCities();
            },
            saveConditions: function() {
                let conditions = {
                    pref: this.pref,
                    city: this.city,
                };
                localStorage.setItem('search_for_property_status_check_conditions', JSON.stringify(conditions));
            },
        },
    }).mount("#search-conditions-form");
}
