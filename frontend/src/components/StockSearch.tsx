import React, { useState } from 'react';
import { Modal, Form, Input, Select, AutoComplete, message } from 'antd';
import { stockApi } from '../services/api';
import type { StockSearchResult, MarketType } from '../types';
import { debounce } from '../utils/debounce';

interface StockSearchProps {
  visible: boolean;
  onCancel: () => void;
  onAdd: (data: { code: string; name: string; market: MarketType }) => Promise<void>;
}

const StockSearch: React.FC<StockSearchProps> = ({ visible, onCancel, onAdd }) => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [options, setOptions] = useState<StockSearchResult[]>([]);
  const [searching, setSearching] = useState(false);

  const handleSearch = debounce(async (keyword: string) => {
    if (!keyword || keyword.length < 2) {
      setOptions([]);
      return;
    }

    setSearching(true);
    try {
      const res = await stockApi.search(keyword);
      setOptions(res.data);
    } catch (error) {
      console.error(error);
    } finally {
      setSearching(false);
    }
  }, 300);

  const handleSelect = (value: string, option: { data: StockSearchResult }) => {
    const stock = option.data;
    form.setFieldsValue({
      code: stock.code,
      name: stock.name,
      market: stock.market,
    });
  };

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields();
      setLoading(true);
      await onAdd(values);
      message.success('添加成功');
      form.resetFields();
      onCancel();
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      title="添加股票"
      open={visible}
      onCancel={onCancel}
      onOk={handleSubmit}
      confirmLoading={loading}
      destroyOnClose
    >
      <Form form={form} layout="vertical">
        <Form.Item label="搜索股票">
          <AutoComplete
            placeholder="输入股票代码或名称搜索"
            onSearch={handleSearch}
            onSelect={handleSelect}
            options={options.map((s) => ({
              value: `${s.code} - ${s.name}`,
              label: (
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>{s.name}</span>
                  <span style={{ color: '#999' }}>
                    {s.code} ({s.market === 'A' ? 'A股' : '港股'})
                  </span>
                </div>
              ),
              data: s,
            }))}
          />
        </Form.Item>

        <Form.Item name="code" label="股票代码" rules={[{ required: true }]}>
          <Input />
        </Form.Item>

        <Form.Item name="name" label="股票名称" rules={[{ required: true }]}>
          <Input />
        </Form.Item>

        <Form.Item name="market" label="市场" rules={[{ required: true }]}>
          <Select>
            <Select.Option value="A">A股</Select.Option>
            <Select.Option value="HK">港股</Select.Option>
          </Select>
        </Form.Item>
      </Form>
    </Modal>
  );
};

export default StockSearch;
