/*
System Name: Reisyworks
Project Name: property_mgr
Encoding: UTF-8
Copyright (C) 2026 Yasuhiro Yamamoto
*/

function createSearchMapVue(
    key,
    zoom,
    lat,
    lng,
    defaultLocationTypes,
    defaultStatuses,
    defaultBrokerageTypes,
    defaultPublishTypes,
) {
    if (key) {
        axios.defaults.headers.common['X-Api-Key'] = key;
    }

    function createIcon(fileName) {
        return L.icon({
            iconUrl: `/static/search_map/images/${fileName}`,
            iconSize: [48, 48],
            iconAnchor: [24, 24],
        });
    }

    const iconsMap = {
        10: { on: createIcon("land_icon_on.png"), off: createIcon("land_icon_off.png") },
        20: { on: createIcon("house_icon_on.png"), off: createIcon("house_icon_off.png") },
        30: { on: createIcon("mansion_icon_on.png"), off: createIcon("mansion_icon_off.png") },
        40: { on: createIcon("business_icon_on.png"), off: createIcon("business_icon_off.png") },
        0:  { on: createIcon("notice_icon_on.png"), off: createIcon("notice_icon_off.png") },
    };

    return Vue.createApp({
        delimiters: ["[[", "]]"],
        data() {
            return {
                conditionAreaIsHidden: true,
                maxDataCount: 100,
                message: "",
                key: key,
                zoom: zoom || 17,
                searchableMinZoom: 15,
                isSearchable: true,
                defaultLat: lat,
                defaultLng: lng,
                url: 'https://{s}.tile.osm.org/{z}/{x}/{y}.png',
                attribution: '&copy; <a href="https://osm.org/copyright">OpenStreetMap</a> contributors',
                mapLocations: [],
                locations: [],
                lastBounds: null,
                clickedOids: {},

                defaultLocationTypes: defaultLocationTypes || [],
                defaultStatuses: defaultStatuses || [],
                defaultBrokerageTypes: defaultBrokerageTypes || [],
                defaultPublishTypes: defaultPublishTypes || [],

                locationTypes: [...(defaultLocationTypes || [])],
                statuses: [...(defaultStatuses || [])],
                brokerageTypes: [...(defaultBrokerageTypes || [])],
                publishTypes: [...(defaultPublishTypes || [])],
                lowerPrice: "",
                upperPrice: "",
                lowerBuildYear: "",
                upperBuildYear: "",
                lowerLandArea: "",
                upperLandArea: "",
                lowerLivingArea: "",
                upperLivingArea: "",
                lowerRoomCount: "",
                upperRoomCount: "",
                isOwnerChange: false,
                hasParking: false,

                map: null,
                markerGroup: null,
                markersMap: {},
                mapLoading: null,
            };
        },
        mounted: function() {
            this.$nextTick(function() {
                this.initMap();
            });
        },
        methods: {
            initMap: function() {
                let mapEl = document.getElementById('id_map');
                if (!mapEl) return;

                this.map = L.map('id_map', {
                    scrollWheelZoom: false,
                    preferCanvas: true,
                }).setView([this.defaultLat, this.defaultLng], this.zoom);

                L.tileLayer(this.url, {
                    attribution: this.attribution,
                }).addTo(this.map);

                this.mapLoading = L.control({ position: 'topleft' });
                this.mapLoading.onAdd = function() {
                    let divLoading = L.DomUtil.create('div', 'map-loading');
                    divLoading.innerHTML = 'Loading...';
                    divLoading.style.display = 'none';
                    divLoading.style.fontSize = '24px';
                    divLoading.style.fontWeight = 'bold';
                    divLoading.style.color = '#dddddd';
                    divLoading.style.backgroundColor = '#999999';
                    divLoading.style.padding = '15px 30px';
                    divLoading.style.borderRadius = '8px';
                    divLoading.style.boxShadow = '0 4px 15px rgba(0,0,0,0.5)';
                    divLoading.style.position = 'fixed';
                    divLoading.style.top = '50%';
                    divLoading.style.left = '50%';
                    divLoading.style.transform = 'translate(-50%, -50%)';
                    divLoading.style.zIndex = '9999';
                    return divLoading;
                };
                this.mapLoading.addTo(this.map);

                this.markerGroup = L.layerGroup().addTo(this.map);

                this.map.on('moveend zoomend', () => {
                    let currentZoom = this.map.getZoom();
                    this.updateZoom(currentZoom);

                    if (this.isSearchable) {
                        let bounds = this.map.getBounds();
                        this.updateBounds(bounds);
                    }
                });

                let initialBounds = this.map.getBounds();
                this.updateBounds(initialBounds);
            },
            getIcon: function(typeId, isClicked) {
                let iconSet = iconsMap[typeId] || iconsMap[0];
                return isClicked ? iconSet.off : iconSet.on;
            },
            showConditions: function() {
                this.conditionAreaIsHidden = false;
            },
            hideConditions: function() {
                this.conditionAreaIsHidden = true;
            },
            submitConditions: function() {
                if (this.isSearchable && this.lastBounds) {
                    this.clearAllMarkers();
                    this.searchPropertyLocations(this.lastBounds);
                }
            },
            clearConditions: function() {
                this.clearSubParams();
                if (this.isSearchable && this.lastBounds) {
                    this.clearAllMarkers();
                    this.searchPropertyLocations(this.lastBounds);
                }
            },
            updateBounds: function(bounds) {
                this.lastBounds = null;
                if (this.isSearchable) {
                    this.lastBounds = bounds;
                    this.searchPropertyLocations(bounds);
                }
            },
            updateZoom: function(zoom) {
                if (zoom < this.searchableMinZoom) {
                    this.clearAllMarkers();
                    this.locations = [];
                    this.message = "ズームインすると物件が表示されます。";
                    this.isSearchable = false;
                } else {
                    this.isSearchable = true;
                }
            },
            clearAllMarkers: function() {
                this.mapLocations = [];
                if (this.markerGroup) {
                    this.markerGroup.clearLayers();
                }
                this.markersMap = {};
            },
            searchPropertyLocations: function(bounds) {
                if (this.mapLocations.length > 200) {
                    this.clearAllMarkers();
                }
                this.locations = [];

                let north = bounds._northEast.lat;
                let south = bounds._southWest.lat;
                let east = bounds._northEast.lng;
                let west = bounds._southWest.lng;

                if (north > 0 && south > 0 && east > 0 && west > 0) {
                    if (this.mapLoading && this.mapLoading.getContainer()) {
                        this.mapLoading.getContainer().style.display = 'block';
                    }

                    let that = this;
                    let params = `north=${north}&south=${south}&east=${east}&west=${west}`;
                    let subParams = this.getSubParams();
                    if (subParams !== "") {
                        params += subParams;
                    }

                    let apiUrl = `/api/search_map_property_locations/?limit=${this.maxDataCount}&${params}`;
                    axios.get(apiUrl)
                        .then(function(res) {
                            that.message = "";
                            let items = res.data.list || [];
                            let dataCount = res.data.count || 0;
                            if (dataCount > that.maxDataCount) {
                                that.message = `検索件数が上限の${that.maxDataCount}件を超えています。${that.maxDataCount}件以上は表示されません。`;
                            }

                            items.forEach(function(item) {
                                let imageUrl = "";
                                if (item.file_oid && item.picture_file_name) {
                                    imageUrl = `/viewer/public_media/property_locations/${item.file_oid}/thumbnails/${item.picture_file_name}`;
                                }
                                let isClicked = !!that.clickedOids[item.oid];
                                let loc = {
                                    oid: item.oid,
                                    linkUrl: `/property/property_location/${item.oid}/`,
                                    latLng: L.latLng(item.lat, item.lng),
                                    propertyLocationTypeId: item.property_location_type_id,
                                    propertyTypeName: item.property_location_type ? item.property_location_type.name : "",
                                    icon: that.getIcon(item.property_location_type_id, isClicked),
                                    imageUrl: imageUrl,
                                    name: item.name,
                                    address: item.address,
                                    priceText: item.price_text,
                                    buildYearMonthText: item.build_year_month_text,
                                    landAreaText: item.land_area_text,
                                    livingAreaText: item.living_area_text,
                                    layoutTypesText: item.layout_types_text,
                                    propertyStatusesText: item.property_statuses_text,
                                    brokerageTypesText: item.brokerage_types_text,
                                    propertyPublishTypesText: item.property_publish_types_text,                                    isOwnerChange: item.is_owner_change,
                                    hasParking: item.has_parking,
                                };

                                let isExists = that.mapLocations.some(m => m.oid === loc.oid);
                                if (!isExists) {
                                    that.mapLocations.push(loc);
                                    that.addLocationMarker(loc);
                                }
                                that.locations.push(loc);
                            });

                            if (that.mapLoading && that.mapLoading.getContainer()) {
                                that.mapLoading.getContainer().style.display = 'none';
                            }
                        })
                        .catch(function() {
                            if (that.mapLoading && that.mapLoading.getContainer()) {
                                that.mapLoading.getContainer().style.display = 'none';
                            }
                            alert("物件の取得に失敗しました。");
                        });
                }
            },
            addLocationMarker: function(loc) {
                if (!this.map || !this.markerGroup) return;
                if (this.markersMap[loc.oid]) return;

                let marker = L.marker(loc.latLng, { icon: loc.icon });
                marker.bindPopup(this.createPopupContent(loc));

                marker.on('click', () => {
                    this.clickedOids[loc.oid] = true;
                    let offIcon = this.getIcon(loc.propertyLocationTypeId, true);
                    loc.icon = offIcon;
                    marker.setIcon(offIcon);
                });

                marker.addTo(this.markerGroup);
                this.markersMap[loc.oid] = marker;
            },
            createPopupContent: function(loc) {
                let imageHtml = loc.imageUrl
                    ? `<img src="${loc.imageUrl}" class="img-fluid" alt="写真">`
                    : `<div class="no-image">No Image</div>`;

                let badges = "";
                if (loc.isOwnerChange) badges += `<span class="badge bg-info text-dark me-1">オーナーチェンジ</span>`;
                if (loc.hasParking) badges += `<span class="badge bg-secondary">駐車場有</span>`;

                let typeId = loc.propertyLocationTypeId;
                let isLand = typeId === 10;
                let landLabel = typeId === 30 ? '敷地' : '土地';
                let buildingLabel = typeId === 30 ? '部屋' : '延床';

                let detailRows = [
                    `<tr><td>【種別】${loc.propertyTypeName || ''}</td></tr>`,
                    `<tr><td>【状況】${loc.propertyStatusesText || '-'}</td></tr>`,
                    `<tr><td>【媒介】${loc.brokerageTypesText || '-'}</td></tr>`,
                    `<tr><td>【公開】${loc.propertyPublishTypesText || '-'}</td></tr>`,
                    `<tr><td>【価格】${loc.priceText || ''}</td></tr>`,
                ];
                if (!isLand) {
                    detailRows.push(`<tr><td>【間取り】${loc.layoutTypesText || '-'}</td></tr>`);
                    detailRows.push(`<tr><td>【築年月】${loc.buildYearMonthText || '-'}</td></tr>`);
                }
                detailRows.push(`<tr><td>【${landLabel}】${loc.landAreaText || '-'}</td></tr>`);
                if (!isLand) {
                    detailRows.push(`<tr><td>【${buildingLabel}】${loc.livingAreaText || '-'}</td></tr>`);
                }
                detailRows.push(`<tr><td>${badges}</td></tr>`);

                return `
                    <table class="popup">
                        <tbody>
                            <tr>
                                <td colspan="2" class="location-name">
                                    <a href="${loc.linkUrl}" target="_blank" rel="noopener noreferrer">${loc.name || '(名称なし)'}</a>
                                </td>
                            </tr>
                            <tr>
                                <td colspan="2" class="location-address">${loc.address || ''}</td>
                            </tr>
                            <tr>
                                <td rowspan="${detailRows.length + 1}" class="location-image">
                                    <a href="${loc.linkUrl}" target="_blank" rel="noopener noreferrer">
                                        ${imageHtml}
                                    </a>
                                </td>
                            </tr>
                            ${detailRows.join('')}
                        </tbody>
                    </table>
                `;
            },
            getSubParams: function() {
                let ans = "";
                if (this.locationTypes.length > 0) ans += "&loc_tp=" + this.locationTypes.join(',');
                if (this.statuses.length > 0) ans += "&status=" + this.statuses.join(',');
                if (this.brokerageTypes.length > 0) ans += "&brk_tp=" + this.brokerageTypes.join(',');
                if (this.publishTypes.length > 0) ans += "&pub=" + this.publishTypes.join(',');
                if (Number(this.lowerPrice) > 0) ans += "&l_prc=" + this.lowerPrice;
                if (Number(this.upperPrice) > 0) ans += "&u_prc=" + this.upperPrice;
                if (Number(this.lowerBuildYear) > 0) ans += "&l_bld_y=" + this.lowerBuildYear;
                if (Number(this.upperBuildYear) > 0) ans += "&u_bld_y=" + this.upperBuildYear;
                if (Number(this.lowerLandArea) > 0) ans += "&l_la=" + this.lowerLandArea;
                if (Number(this.upperLandArea) > 0) ans += "&u_la=" + this.upperLandArea;
                if (Number(this.lowerLivingArea) > 0) ans += "&l_lva=" + this.lowerLivingArea;
                if (Number(this.upperLivingArea) > 0) ans += "&u_lva=" + this.upperLivingArea;
                if (Number(this.lowerRoomCount) > 0) ans += "&l_rm=" + this.lowerRoomCount;
                if (Number(this.upperRoomCount) > 0) ans += "&u_rm=" + this.upperRoomCount;
                if (this.isOwnerChange) ans += "&own_chg=true";
                if (this.hasParking) ans += "&prk=true";
                return ans;
            },
            clearSubParams: function() {
                this.locationTypes = [...this.defaultLocationTypes];
                this.statuses = [...this.defaultStatuses];
                this.brokerageTypes = [...this.defaultBrokerageTypes];
                this.publishTypes = [...this.defaultPublishTypes];
                this.lowerPrice = "";
                this.upperPrice = "";
                this.lowerBuildYear = "";
                this.upperBuildYear = "";
                this.lowerLandArea = "";
                this.upperLandArea = "";
                this.lowerLivingArea = "";
                this.upperLivingArea = "";
                this.lowerRoomCount = "";
                this.upperRoomCount = "";
                this.isOwnerChange = false;
                this.hasParking = false;
            },
        },
    }).mount("#contents");
}
